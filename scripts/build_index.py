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
from src.embedder import TextEmbedder
from src.index_builder import IndexBuilder
from src.utils import ensure_dir, save_json

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build record-aware corpus + FAISS index")
    parser.add_argument("--config", default="configs/config.yaml", help="Path to config yaml")
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)

    csv_path = cfg.path("data", "csv_path")
    artifact_dir = cfg.path("output", "artifact_dir")
    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))

    LOGGER.info("Loading csv: %s", csv_path)
    df = load_and_standardize_csv(csv_path)

    LOGGER.info("Building record-aware corpus")
    corpus_df = build_record_aware_corpus(df)
    chunks_df, chunk_stats = build_record_aware_chunks(corpus_df)

    corpus_dir = artifact_dir / "corpus"
    ensure_dir(corpus_dir)
    corpus_csv = corpus_dir / "corpus.csv"
    corpus_json = corpus_dir / "corpus.json"
    chunk_stats_json = corpus_dir / "chunk_stats.json"

    corpus_df.to_csv(corpus_csv, index=False, encoding="utf-8-sig")
    chunks_df.to_json(corpus_json, orient="records", force_ascii=False, indent=2)
    save_json(chunk_stats_json, chunk_stats)
    LOGGER.info("Saved corpus artifacts to %s", corpus_dir)

    embedder = TextEmbedder(
        model_name=model_name,
        use_prefix=use_prefix,
        normalize_embeddings=normalize,
        batch_size=batch_size,
    )

    builder = IndexBuilder(embedder)
    embeddings, index = builder.build(chunks_df)

    embeddings_dir = artifact_dir / "embeddings"
    index_dir = artifact_dir / "index"
    ensure_dir(embeddings_dir)
    ensure_dir(index_dir)

    safe_model_name = model_name.replace("/", "_")
    embeddings_path = embeddings_dir / f"{safe_model_name}_doc_embeddings.npy"
    index_path = index_dir / f"{safe_model_name}_faiss.index"
    metadata_path = index_dir / "metadata.json"

    builder.save(
        embeddings=embeddings,
        index=index,
        chunks_df=chunks_df,
        embeddings_path=embeddings_path,
        index_path=index_path,
        metadata_path=metadata_path,
    )

    LOGGER.info("Model: %s", model_name)
    LOGGER.info("Total records: %d", len(corpus_df))
    LOGGER.info("Total chunks: %d", len(chunks_df))
    LOGGER.info("Index vectors: %d", index.ntotal)
    LOGGER.info("Saved index artifacts to %s", index_dir)


if __name__ == "__main__":
    main()
