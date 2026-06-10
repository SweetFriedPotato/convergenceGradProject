from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.chunking import build_record_aware_chunks
from src.config import Config
from src.corpus_builder import build_record_aware_corpus
from src.data_loader import load_and_standardize_csv
from src.utils import ensure_dir, save_json

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build record-aware corpus artifacts only")
    parser.add_argument("--config", default="configs/config.yaml", help="Path to config yaml")
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    csv_path = cfg.path("data", "csv_path")
    artifact_dir = cfg.path("output", "artifact_dir")

    df = load_and_standardize_csv(csv_path)
    corpus_df = build_record_aware_corpus(df)
    chunks_df, chunk_stats = build_record_aware_chunks(corpus_df)

    corpus_dir = artifact_dir / "corpus"
    ensure_dir(corpus_dir)

    corpus_df.to_csv(corpus_dir / "corpus.csv", index=False, encoding="utf-8-sig")
    chunks_df.to_json(corpus_dir / "corpus.json", orient="records", force_ascii=False, indent=2)
    save_json(corpus_dir / "chunk_stats.json", chunk_stats)

    LOGGER.info("Saved corpus artifacts to %s", corpus_dir)
    LOGGER.info("records=%d chunks=%d", len(corpus_df), len(chunks_df))


if __name__ == "__main__":
    main()
