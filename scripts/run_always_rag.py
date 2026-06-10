from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Any

import yaml
from tqdm import tqdm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config
from src.embedder import TextEmbedder
from src.evaluate_retrieval import load_eval_questions
from src.generator import OpenAICompatibleGenerator, build_rag_messages
from src.index_builder import IndexBuilder
from src.reranker import CrossEncoderReranker
from src.retriever import DenseRetriever
from src.utils import ensure_dir

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def _load_model_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _select_dense_contexts(retriever: DenseRetriever, question: str, context_top_k: int) -> list[dict[str, Any]]:
    return retriever.search(question, top_k=context_top_k)


def _select_rerank_contexts(
    retriever: DenseRetriever,
    reranker: CrossEncoderReranker,
    question: str,
    dense_top_k: int,
    context_top_k: int,
) -> list[dict[str, Any]]:
    dense_candidates = retriever.search(question, top_k=dense_top_k)
    return reranker.rerank(query=question, candidates=dense_candidates, top_n=context_top_k)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Always RAG baseline on an evaluation split")
    parser.add_argument("--config", default="configs/config.yaml", help="Main config path")
    parser.add_argument("--model_config", default="configs/model_config.yaml", help="Reranker config path")
    parser.add_argument(
        "--eval_path",
        default=None,
        help="Optional eval JSON path (default: config evaluation.eval_dev_path)",
    )
    parser.add_argument(
        "--split_name",
        default="dev",
        help="Split label to store in output rows (default: dev)",
    )
    parser.add_argument(
        "--mode",
        choices=["dense", "rerank", "both"],
        default="both",
        help="Retrieval mode for generation",
    )
    parser.add_argument(
        "--context_top_k",
        type=int,
        default=None,
        help="Number of retrieved contexts to include in the generation prompt",
    )
    parser.add_argument(
        "--dense_top_k",
        type=int,
        default=None,
        help="Dense candidate size before reranking (rerank mode only)",
    )
    parser.add_argument(
        "--output_dir",
        default=None,
        help="Optional output directory (default: artifacts/generation)",
    )
    parser.add_argument(
        "--output_path",
        default=None,
        help="Optional output JSONL path. Use only with --mode dense or --mode rerank.",
    )
    args = parser.parse_args()

    if args.output_path and args.mode == "both":
        raise ValueError("--output_path can only be used when --mode is dense or rerank.")

    cfg = Config.from_yaml(args.config)
    model_cfg = _load_model_config(args.model_config)

    eval_path = Path(args.eval_path).resolve() if args.eval_path else cfg.path("evaluation", "eval_dev_path")
    artifact_dir = cfg.path("output", "artifact_dir")
    output_dir = Path(args.output_dir) if args.output_dir else artifact_dir / "generation"
    ensure_dir(output_dir)
    generator = OpenAICompatibleGenerator.from_env()
    split_name = str(args.split_name)

    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))
    retrieval_top_k = int(cfg.get("retrieval", "top_k", default=5))

    rerank_cfg = model_cfg.get("rerank", {})
    reranker_model_name = str(rerank_cfg.get("model_name", "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"))
    dense_top_k = int(args.dense_top_k or rerank_cfg.get("dense_top_k", 20))
    context_top_k = int(args.context_top_k or rerank_cfg.get("rerank_top_n", retrieval_top_k))

    safe_embedder_name = model_name.replace("/", "_")
    index_path = artifact_dir / "index" / f"{safe_embedder_name}_faiss.index"
    metadata_path = artifact_dir / "index" / "metadata.json"

    embedder = TextEmbedder(
        model_name=model_name,
        use_prefix=use_prefix,
        normalize_embeddings=normalize,
        batch_size=batch_size,
    )
    index, metadata_df = IndexBuilder.load(index_path=index_path, metadata_path=metadata_path)
    retriever = DenseRetriever(embedder=embedder, index=index, metadata_df=metadata_df)
    questions = load_eval_questions(eval_path)

    reranker: CrossEncoderReranker | None = None
    if args.mode in {"rerank", "both"}:
        reranker = CrossEncoderReranker(model_name=reranker_model_name)

    LOGGER.info("Split: %s", split_name)
    LOGGER.info("Eval path: %s", eval_path)
    LOGGER.info("Generator model: %s", generator.model_name)
    LOGGER.info("Embedder model: %s", model_name)
    LOGGER.info("Mode: %s", args.mode)
    LOGGER.info("Questions: %d", len(questions))

    modes = ["dense", "rerank"] if args.mode == "both" else [args.mode]
    for mode in modes:
        rows: list[dict[str, Any]] = []
        route = "always_rag_dense" if mode == "dense" else "always_rag_rerank"
        output_path = Path(args.output_path) if args.output_path else output_dir / f"{route}_{split_name}.jsonl"

        for q in tqdm(questions, desc=route):
            started = time.perf_counter()
            if mode == "dense":
                selected_contexts = _select_dense_contexts(
                    retriever=retriever,
                    question=q.question,
                    context_top_k=context_top_k,
                )
            else:
                if reranker is None:
                    raise RuntimeError("Reranker was not initialized for rerank mode.")
                selected_contexts = _select_rerank_contexts(
                    retriever=retriever,
                    reranker=reranker,
                    question=q.question,
                    dense_top_k=dense_top_k,
                    context_top_k=context_top_k,
                )

            result = generator.generate(build_rag_messages(q.question, selected_contexts))
            latency_sec = time.perf_counter() - started

            rows.append(
                {
                    "question_id": q.question_id,
                    "question": q.question,
                    "question_type": q.question_type,
                    "route": route,
                    "answer": result.answer,
                    "used_context_ids": [str(x.get("record_id", "")) for x in selected_contexts],
                    "used_context_texts": [str(x.get("full_doc_text", "")) for x in selected_contexts],
                    "latency_sec": latency_sec,
                    "token_usage": result.token_usage,
                    "model_name": result.model_name,
                    "split": split_name,
                }
            )

        _write_jsonl(output_path, rows)
        LOGGER.info("Saved %s outputs to %s", route, output_path)


if __name__ == "__main__":
    main()
