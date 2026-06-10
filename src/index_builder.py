from __future__ import annotations

from pathlib import Path

import faiss
import numpy as np
import pandas as pd

from .embedder import TextEmbedder
from .utils import ensure_dir, load_json, save_json


class IndexBuilder:
    def __init__(self, embedder: TextEmbedder) -> None:
        self.embedder = embedder

    def build(self, chunks_df: pd.DataFrame) -> tuple[np.ndarray, faiss.Index]:
        texts = chunks_df["chunk_text"].tolist()
        embeddings = self.embedder.encode_passages(texts)
        if embeddings.dtype != np.float32:
            embeddings = embeddings.astype(np.float32)

        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        return embeddings, index

    @staticmethod
    def save(
        embeddings: np.ndarray,
        index: faiss.Index,
        chunks_df: pd.DataFrame,
        embeddings_path: str | Path,
        index_path: str | Path,
        metadata_path: str | Path,
    ) -> None:
        embeddings_path = Path(embeddings_path)
        index_path = Path(index_path)
        metadata_path = Path(metadata_path)

        ensure_dir(embeddings_path.parent)
        ensure_dir(index_path.parent)
        ensure_dir(metadata_path.parent)

        np.save(embeddings_path, embeddings)
        faiss.write_index(index, str(index_path))

        metadata = chunks_df.to_dict(orient="records")
        save_json(metadata_path, metadata)

    @staticmethod
    def load(index_path: str | Path, metadata_path: str | Path) -> tuple[faiss.Index, pd.DataFrame]:
        index = faiss.read_index(str(index_path))
        metadata = load_json(Path(metadata_path))
        metadata_df = pd.DataFrame(metadata)
        return index, metadata_df
