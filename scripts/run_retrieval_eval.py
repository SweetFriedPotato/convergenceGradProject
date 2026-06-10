from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config
from src.embedder import TextEmbedder
from src.evaluate_retrieval import evaluate_retrieval, load_eval_questions
from src.index_builder import IndexBuilder
from src.retriever import DenseRetriever
from src.utils import ensure_dir, save_json

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run retrieval evaluation (overall/per-type Recall, MRR, multi-gold coverage)"
    )
    parser.add_argument("--config", default="configs/config.yaml", help="Path to config yaml")
    parser.add_argument("--eval_path", default=None, help="Optional eval question file path")
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)

    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))

    eval_path = args.eval_path or str(cfg.path("evaluation", "eval_path"))

    artifact_dir = cfg.path("output", "artifact_dir")
    index_dir = artifact_dir / "index"
    evaluation_dir = artifact_dir / "evaluation"
    ensure_dir(evaluation_dir)

    safe_model_name = model_name.replace("/", "_")
    index_path = index_dir / f"{safe_model_name}_faiss.index"
    metadata_path = index_dir / "metadata.json"

    embedder = TextEmbedder(
        model_name=model_name,
        use_prefix=use_prefix,
        normalize_embeddings=normalize,
        batch_size=batch_size,
    )
    index, metadata_df = IndexBuilder.load(index_path=index_path, metadata_path=metadata_path)
    retriever = DenseRetriever(embedder=embedder, index=index, metadata_df=metadata_df)

    questions = load_eval_questions(eval_path)
    metrics, metrics_by_type, details_df = evaluate_retrieval(retriever, questions, ks=(1, 3, 5))

    metrics_path = evaluation_dir / "retrieval_metrics.json"
    metrics_by_type_path = evaluation_dir / "retrieval_metrics_by_type.json"
    details_path = evaluation_dir / "retrieval_details.csv"

    save_json(metrics_path, metrics)
    save_json(metrics_by_type_path, metrics_by_type)
    details_df.to_csv(details_path, index=False, encoding="utf-8-sig")

    LOGGER.info("Eval questions: %d", len(questions))
    LOGGER.info(
        "Recall@1=%.4f Recall@3=%.4f Recall@5=%.4f MRR=%.4f",
        metrics["recall@1"],
        metrics["recall@3"],
        metrics["recall@5"],
        metrics["mrr"],
    )
    LOGGER.info(
        "MultiGoldCoverage@1=%.4f @3=%.4f @5=%.4f",
        metrics["multi_gold_coverage@1"],
        metrics["multi_gold_coverage@3"],
        metrics["multi_gold_coverage@5"],
    )
    LOGGER.info("Saved metrics: %s", metrics_path)
    LOGGER.info("Saved per-type metrics: %s", metrics_by_type_path)
    LOGGER.info("Saved details: %s", details_path)


if __name__ == "__main__":
    main()
