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
from src.index_builder import IndexBuilder
from src.retriever import DenseRetriever

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="CLI retrieval demo")
    parser.add_argument("--query", required=True, help="User query")
    parser.add_argument("--top_k", type=int, default=3, help="Top-k results")
    parser.add_argument("--config", default="configs/config.yaml", help="Path to config yaml")
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))

    artifact_dir = cfg.path("output", "artifact_dir")
    index_dir = artifact_dir / "index"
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

    results = retriever.search(args.query, top_k=args.top_k)

    LOGGER.info("Query: %s", args.query)
    for r in results:
        print(f"[Rank {r['rank']}] score={r['score']:.4f} | 번호={r['record_id']} | 작품명={r['title']}")
        print(f"  형식·크기: {r['form_size']}")
        print(f"  기법: {r['technique']}")
        print(f"  작품해설(요약): {r['description_preview']}")
        print()


if __name__ == "__main__":
    main()
