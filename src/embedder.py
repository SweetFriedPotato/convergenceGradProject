from __future__ import annotations

from typing import Iterable

import numpy as np
from sentence_transformers import SentenceTransformer


class TextEmbedder:
    def __init__(
        self,
        model_name: str,
        use_prefix: bool = True,
        normalize_embeddings: bool = True,
        batch_size: int = 32,
    ) -> None:
        self.model_name = model_name
        self.use_prefix = use_prefix
        self.normalize_embeddings = normalize_embeddings
        self.batch_size = batch_size
        self.model = SentenceTransformer(model_name)

    def _prepend(self, texts: Iterable[str], prefix: str) -> list[str]:
        if not self.use_prefix:
            return list(texts)
        return [f"{prefix}: {text}" for text in texts]

    def encode_passages(self, passages: Iterable[str]) -> np.ndarray:
        inputs = self._prepend(passages, "passage")
        vectors = self.model.encode(
            inputs,
            batch_size=self.batch_size,
            normalize_embeddings=self.normalize_embeddings,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return vectors.astype(np.float32)

    def encode_queries(self, queries: Iterable[str]) -> np.ndarray:
        inputs = self._prepend(queries, "query")
        vectors = self.model.encode(
            inputs,
            batch_size=self.batch_size,
            normalize_embeddings=self.normalize_embeddings,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return vectors.astype(np.float32)
