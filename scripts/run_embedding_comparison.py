from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.chunking import build_record_aware_chunks
from src.config import Config
from src.corpus_builder import build_record_aware_corpus
from src.data_loader import load_and_standardize_csv
from src.embedder import TextEmbedder
from src.evaluate_retrieval import evaluate_retrieval, load_eval_questions
from src.index_builder import IndexBuilder
from src.retriever import DenseRetriever
from src.utils import ensure_dir, save_json

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def _to_rows(overall: dict[str, float], per_type: dict[str, dict[str, float]], model_name: str) -> list[dict[str, Any]]:
    row = {"model": model_name, "scope": "overall", **overall}
    rows = [row]
    for q_type, metrics in per_type.items():
        rows.append({"model": model_name, "scope": q_type, **metrics})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare embedding models on the same retrieval pipeline")
    parser.add_argument("--config", default="configs/config.yaml", help="Path to config yaml")
    parser.add_argument("--eval_path", default=None, help="Optional eval set path")
    parser.add_argument(
        "--models",
        default=None,
        help="Comma-separated model names to override config embedding.candidate_models",
    )
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    eval_path = args.eval_path or str(cfg.path("evaluation", "eval_path"))

    if args.models:
        model_names = [m.strip() for m in args.models.split(",") if m.strip()]
    else:
        model_names = cfg.get("embedding", "candidate_models", default=None)
        if not model_names:
            model_names = [cfg.get("embedding", "model_name")]

    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))

    csv_path = cfg.path("data", "csv_path")
    artifact_dir = cfg.path("output", "artifact_dir")

    df = load_and_standardize_csv(csv_path)
    corpus_df = build_record_aware_corpus(df)
    chunks_df, _ = build_record_aware_chunks(corpus_df)
    questions = load_eval_questions(eval_path)

    comparison_dir = artifact_dir / "evaluation" / "model_comparison"
    ensure_dir(comparison_dir)

    summary_rows: list[dict[str, Any]] = []

    for model_name in model_names:
        LOGGER.info("Evaluating embedding model: %s", model_name)

        embedder = TextEmbedder(
            model_name=model_name,
            use_prefix=use_prefix,
            normalize_embeddings=normalize,
            batch_size=batch_size,
        )
        builder = IndexBuilder(embedder)
        embeddings, index = builder.build(chunks_df)

        safe_model_name = model_name.replace("/", "_")
        embeddings_path = artifact_dir / "embeddings" / f"{safe_model_name}_doc_embeddings.npy"
        index_path = artifact_dir / "index" / f"{safe_model_name}_faiss.index"
        metadata_path = artifact_dir / "index" / f"{safe_model_name}_metadata.json"

        builder.save(
            embeddings=embeddings,
            index=index,
            chunks_df=chunks_df,
            embeddings_path=embeddings_path,
            index_path=index_path,
            metadata_path=metadata_path,
        )

        retriever = DenseRetriever(embedder=embedder, index=index, metadata_df=chunks_df)
        overall, per_type, details_df = evaluate_retrieval(retriever, questions, ks=(1, 3, 5))

        save_json(comparison_dir / f"{safe_model_name}_metrics.json", overall)
        save_json(comparison_dir / f"{safe_model_name}_metrics_by_type.json", per_type)
        details_df.to_csv(comparison_dir / f"{safe_model_name}_details.csv", index=False, encoding="utf-8-sig")

        summary_rows.extend(_to_rows(overall, per_type, model_name))

    summary_df = pd.DataFrame(summary_rows)
    summary_csv = comparison_dir / "embedding_comparison_summary.csv"
    summary_json = comparison_dir / "embedding_comparison_summary.json"
    summary_df.to_csv(summary_csv, index=False, encoding="utf-8-sig")
    with summary_json.open("w", encoding="utf-8") as f:
        json.dump(summary_rows, f, ensure_ascii=False, indent=2)

    LOGGER.info("Saved model comparison summary: %s", summary_csv)


if __name__ == "__main__":
    main()
