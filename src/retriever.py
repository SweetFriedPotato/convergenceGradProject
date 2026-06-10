from __future__ import annotations

from typing import Any

import faiss
import pandas as pd

from .embedder import TextEmbedder


class DenseRetriever:
    def __init__(self, embedder: TextEmbedder, index: faiss.Index, metadata_df: pd.DataFrame) -> None:
        self.embedder = embedder
        self.index = index
        self.metadata_df = metadata_df.reset_index(drop=True)

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        query_vec = self.embedder.encode_queries([query])
        scores, indices = self.index.search(query_vec, top_k)

        results: list[dict[str, Any]] = []
        for rank, (score, idx) in enumerate(zip(scores[0], indices[0]), start=1):
            if idx < 0:
                continue
            row = self.metadata_df.iloc[int(idx)]
            results.append(
                {
                    "rank": rank,
                    "score": float(score),
                    "record_id": str(row.get("record_id", "")),
                    "title": str(row.get("title", "")),
                    "form_size": str(row.get("form_size", "")),
                    "technique": str(row.get("technique", "")),
                    "description_preview": str(row.get("description", ""))[:220],
                    "full_doc_text": str(row.get("doc_text", "")),
                }
            )
        return results
