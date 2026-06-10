from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config
from src.embedder import TextEmbedder
from src.evaluate_retrieval import evaluate_retrieval, load_eval_questions
from src.index_builder import IndexBuilder
from src.reranker import CrossEncoderReranker
from src.retriever import DenseRetriever
from src.utils import ensure_dir, save_json

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


class RerankEvalRetriever:
    def __init__(
        self,
        dense_retriever: DenseRetriever,
        reranker: CrossEncoderReranker,
        dense_top_k: int,
        rerank_top_n: int,
    ) -> None:
        self.dense_retriever = dense_retriever
        self.reranker = reranker
        self.dense_top_k = dense_top_k
        self.rerank_top_n = rerank_top_n

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        # Fetch dense candidates, rerank, then enforce rerank_top_n budget.
        dense_candidates = self.dense_retriever.search(query, top_k=self.dense_top_k)
        reranked = self.reranker.rerank(query=query, candidates=dense_candidates, top_n=self.rerank_top_n)
        return reranked[: min(top_k, self.rerank_top_n)]


def _load_model_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate dense retrieval before/after cross-encoder reranking")
    parser.add_argument("--config", default="configs/config.yaml", help="Main config path")
    parser.add_argument("--model_config", default="configs/model_config.yaml", help="Reranker config path")
    parser.add_argument("--eval_path", default=None, help="Optional eval path (defaults to eval_dev_path)")
    parser.add_argument("--dense_top_k", type=int, default=None, help="Override dense candidate size")
    parser.add_argument("--rerank_top_n", type=int, default=None, help="Override rerank output size")
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    mcfg = _load_model_config(args.model_config)

    rerank_cfg = mcfg.get("rerank", {})
    reranker_model_name = str(rerank_cfg.get("model_name", "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"))
    dense_top_k = int(args.dense_top_k or rerank_cfg.get("dense_top_k", 20))
    rerank_top_n = int(args.rerank_top_n or rerank_cfg.get("rerank_top_n", 5))
    eval_ks = tuple(int(x) for x in rerank_cfg.get("eval_ks", [3, 5]))

    eval_path = args.eval_path or str(cfg.path("evaluation", "eval_dev_path"))

    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))

    artifact_dir = cfg.path("output", "artifact_dir")
    index_dir = artifact_dir / "index"
    rerank_dir = artifact_dir / "rerank"
    ensure_dir(rerank_dir)

    safe_embedder_name = model_name.replace("/", "_")
    index_path = index_dir / f"{safe_embedder_name}_faiss.index"
    metadata_path = index_dir / "metadata.json"

    embedder = TextEmbedder(
        model_name=model_name,
        use_prefix=use_prefix,
        normalize_embeddings=normalize,
        batch_size=batch_size,
    )
    index, metadata_df = IndexBuilder.load(index_path=index_path, metadata_path=metadata_path)
    dense_retriever = DenseRetriever(embedder=embedder, index=index, metadata_df=metadata_df)

    questions = load_eval_questions(eval_path)

    dense_overall, dense_by_type, dense_details = evaluate_retrieval(
        retriever=dense_retriever,
        questions=questions,
        ks=eval_ks,
    )

    reranker = CrossEncoderReranker(model_name=reranker_model_name)
    rerank_retriever = RerankEvalRetriever(
        dense_retriever=dense_retriever,
        reranker=reranker,
        dense_top_k=dense_top_k,
        rerank_top_n=rerank_top_n,
    )

    rerank_overall, rerank_by_type, rerank_details = evaluate_retrieval(
        retriever=rerank_retriever,
        questions=questions,
        ks=eval_ks,
    )

    comparison = {
        "config": {
            "eval_path": eval_path,
            "embedder_model": model_name,
            "reranker_model": reranker_model_name,
            "dense_top_k": dense_top_k,
            "rerank_top_n": rerank_top_n,
            "eval_ks": list(eval_ks),
        },
        "dense_before": dense_overall,
        "rerank_after": rerank_overall,
    }

    save_json(rerank_dir / "rerank_comparison_overall.json", comparison)
    save_json(rerank_dir / "dense_metrics_by_type.json", dense_by_type)
    save_json(rerank_dir / "rerank_metrics_by_type.json", rerank_by_type)
    dense_details.to_csv(rerank_dir / "dense_details.csv", index=False, encoding="utf-8-sig")
    rerank_details.to_csv(rerank_dir / "rerank_details.csv", index=False, encoding="utf-8-sig")

    LOGGER.info("Saved overall comparison: %s", rerank_dir / "rerank_comparison_overall.json")
    LOGGER.info("Saved dense/rerank per-type metrics and detail files in %s", rerank_dir)


if __name__ == "__main__":
    main()
