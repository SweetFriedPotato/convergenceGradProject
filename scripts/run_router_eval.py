from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from collections import Counter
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
from src.generator import OpenAICompatibleGenerator, build_llm_only_messages, build_rag_messages
from src.index_builder import IndexBuilder
from src.reranker import CrossEncoderReranker
from src.retriever import DenseRetriever
from src.router import UtilityRouter, build_router_features
from src.utils import ensure_dir, save_json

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


def _load_jsonl_map(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    rows: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            rows[str(row["question_id"])] = row
    return rows


def _load_router(path: str | Path | None) -> UtilityRouter:
    if not path:
        return UtilityRouter()
    return UtilityRouter.from_json(path)


def _select_rerank_contexts(
    retriever: DenseRetriever,
    reranker: CrossEncoderReranker,
    question: str,
    dense_top_k: int,
    context_top_k: int,
) -> list[dict[str, Any]]:
    dense_candidates = retriever.search(question, top_k=dense_top_k)
    return reranker.rerank(query=question, candidates=dense_candidates, top_n=context_top_k)


def _generate_row(
    *,
    question: Any,
    route: str,
    generator: OpenAICompatibleGenerator,
    dense_contexts: list[dict[str, Any]],
    rerank_contexts: list[dict[str, Any]],
    cache_rows: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    cache_key = {
        "llm_only": "llm_only",
        "rag_dense": "always_rag_dense",
        "rag_rerank": "always_rag_rerank",
    }[route]
    cache = cache_rows.get(cache_key, {}).get(question.question_id)

    if cache is not None:
        return {
            "answer": cache.get("answer", ""),
            "used_context_ids": cache.get("used_context_ids", []),
            "used_context_texts": cache.get("used_context_texts", []),
            "latency_sec": float(cache.get("latency_sec", 0.0)),
            "token_usage": cache.get("token_usage", {}),
            "model_name": cache.get("model_name", generator.model_name),
        }

    started = time.perf_counter()
    if route == "llm_only":
        result = generator.generate(build_llm_only_messages(question.question))
        return {
            "answer": result.answer,
            "used_context_ids": [],
            "used_context_texts": [],
            "latency_sec": time.perf_counter() - started,
            "token_usage": result.token_usage,
            "model_name": result.model_name,
        }

    selected_contexts = dense_contexts if route == "rag_dense" else rerank_contexts
    result = generator.generate(build_rag_messages(question.question, selected_contexts))
    return {
        "answer": result.answer,
        "used_context_ids": [str(x.get("record_id", "")) for x in selected_contexts],
        "used_context_texts": [str(x.get("full_doc_text", "")) for x in selected_contexts],
        "latency_sec": time.perf_counter() - started,
        "token_usage": result.token_usage,
        "model_name": result.model_name,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run heuristic router MVP on an evaluation split")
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
        "--output_path",
        default=None,
        help="Optional output JSONL path (default: artifacts/generation/router_<split_name>.jsonl)",
    )
    parser.add_argument(
        "--rules_path",
        default=None,
        help="Optional router rules JSON path (default: <output_path stem>_rules.json)",
    )
    parser.add_argument(
        "--router_config_path",
        default=None,
        help="Optional utility router config JSON path. If omitted, src.router defaults are used.",
    )
    parser.add_argument(
        "--reuse_baselines",
        action="store_true",
        help="Reuse existing baseline JSONL outputs when present instead of generating again",
    )
    parser.add_argument(
        "--llm_only_path",
        default=None,
        help="Optional LLM Only baseline JSONL path for --reuse_baselines",
    )
    parser.add_argument(
        "--always_rag_dense_path",
        default=None,
        help="Optional Always RAG dense baseline JSONL path for --reuse_baselines",
    )
    parser.add_argument(
        "--always_rag_rerank_path",
        default=None,
        help="Optional Always RAG rerank baseline JSONL path for --reuse_baselines",
    )
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    model_cfg = _load_model_config(args.model_config)

    eval_path = Path(args.eval_path).resolve() if args.eval_path else cfg.path("evaluation", "eval_dev_path")
    artifact_dir = cfg.path("output", "artifact_dir")
    generation_dir = artifact_dir / "generation"
    split_name = str(args.split_name)
    output_path = Path(args.output_path) if args.output_path else generation_dir / f"router_{split_name}.jsonl"
    rules_path = Path(args.rules_path) if args.rules_path else output_path.with_name(f"{output_path.stem}_rules.json")

    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))
    retrieval_top_k = int(cfg.get("retrieval", "top_k", default=5))

    rerank_cfg = model_cfg.get("rerank", {})
    reranker_model_name = str(rerank_cfg.get("model_name", "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"))
    dense_top_k = int(rerank_cfg.get("dense_top_k", 20))
    context_top_k = int(rerank_cfg.get("rerank_top_n", retrieval_top_k))

    generator = OpenAICompatibleGenerator.from_env()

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
    reranker = CrossEncoderReranker(model_name=reranker_model_name)
    questions = load_eval_questions(eval_path)
    titles = [str(x) for x in metadata_df["title"].dropna().astype(str).tolist()]

    router = _load_router(args.router_config_path)
    llm_only_path = Path(args.llm_only_path) if args.llm_only_path else generation_dir / f"llm_only_{split_name}.jsonl"
    always_rag_dense_path = (
        Path(args.always_rag_dense_path)
        if args.always_rag_dense_path
        else generation_dir / f"always_rag_dense_{split_name}.jsonl"
    )
    always_rag_rerank_path = (
        Path(args.always_rag_rerank_path)
        if args.always_rag_rerank_path
        else generation_dir / f"always_rag_rerank_{split_name}.jsonl"
    )
    cache_rows = {
        "llm_only": _load_jsonl_map(llm_only_path) if args.reuse_baselines else {},
        "always_rag_dense": (
            _load_jsonl_map(always_rag_dense_path) if args.reuse_baselines else {}
        ),
        "always_rag_rerank": (
            _load_jsonl_map(always_rag_rerank_path) if args.reuse_baselines else {}
        ),
    }

    LOGGER.info("Split: %s", split_name)
    LOGGER.info("Eval path: %s", eval_path)
    LOGGER.info("Generator model: %s", generator.model_name)
    LOGGER.info("Embedder model: %s", model_name)
    LOGGER.info("Reranker model: %s", reranker_model_name)
    LOGGER.info("Router version: %s", router.version)
    LOGGER.info("Router config path: %s", args.router_config_path or "<default>")
    LOGGER.info("Questions: %d", len(questions))
    LOGGER.info("Reuse baselines: %s", args.reuse_baselines)
    if args.reuse_baselines:
        LOGGER.info("LLM Only cache: %s", llm_only_path)
        LOGGER.info("Always RAG dense cache: %s", always_rag_dense_path)
        LOGGER.info("Always RAG rerank cache: %s", always_rag_rerank_path)

    rows: list[dict[str, Any]] = []
    route_counter: Counter[str] = Counter()

    for q in tqdm(questions, desc="router"):
        started = time.perf_counter()
        dense_candidates = retriever.search(q.question, top_k=max(dense_top_k, context_top_k, 2))
        dense_contexts = dense_candidates[:context_top_k]
        features = build_router_features(
            question=q.question,
            question_type=q.question_type,
            dense_candidates=dense_candidates,
            context_top_k=context_top_k,
            titles=titles,
        )
        decision = router.decide(features)

        rerank_contexts: list[dict[str, Any]] = []
        if decision.route == "rag_rerank":
            rerank_contexts = reranker.rerank(query=q.question, candidates=dense_candidates[:dense_top_k], top_n=context_top_k)

        generated = _generate_row(
            question=q,
            route=decision.route,
            generator=generator,
            dense_contexts=dense_contexts,
            rerank_contexts=rerank_contexts,
            cache_rows=cache_rows,
        )
        total_latency_sec = (time.perf_counter() - started) + float(generated["latency_sec"])

        row = {
            "question_id": q.question_id,
            "question": q.question,
            "question_type": q.question_type,
            "features": decision.features,
            "utility_scores": decision.utility_scores,
            "router_score": decision.router_score,
            "route": decision.route,
            "route_reason": decision.reason,
            "answer": generated["answer"],
            "used_context_ids": generated["used_context_ids"],
            "used_context_texts": generated["used_context_texts"],
            "latency_sec": total_latency_sec,
            "token_usage": generated["token_usage"],
            "model_name": generated["model_name"],
            "split": split_name,
        }
        rows.append(row)
        route_counter[decision.route] += 1

    _write_jsonl(output_path, rows)
    save_json(
        rules_path,
        {
            "router_rules": router.export_rules(),
            "router_config_path": args.router_config_path,
            "utility_formula": {
                "U_dense": "alpha*T + beta*R + eta*Gap + delta*E - gamma*C",
                "U_rerank": "alpha*T + beta*(1-Gap) + mu*M - gamma*C",
                "U_llm": "lambda_llm*L - alpha*T - 0.05*E",
                "route": "argmax(U_llm, U_dense, U_rerank)",
            },
            "route_distribution": dict(route_counter),
            "reuse_baselines": bool(args.reuse_baselines),
            "baseline_paths": {
                "llm_only": str(llm_only_path),
                "always_rag_dense": str(always_rag_dense_path),
                "always_rag_rerank": str(always_rag_rerank_path),
            },
            "dense_top_k": dense_top_k,
            "context_top_k": context_top_k,
            "reranker_model_name": reranker_model_name,
        },
    )

    LOGGER.info("Saved router outputs to %s", output_path)
    LOGGER.info("Saved router rules to %s", rules_path)
    LOGGER.info("Route distribution: %s", dict(route_counter))


if __name__ == "__main__":
    main()
