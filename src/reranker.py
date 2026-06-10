from __future__ import annotations

from typing import Any

from sentence_transformers import CrossEncoder


class CrossEncoderReranker:
    def __init__(self, model_name: str, max_length: int = 512) -> None:
        self.model_name = model_name
        self.model = CrossEncoder(model_name, max_length=max_length)

    def rerank(self, query: str, candidates: list[dict[str, Any]], top_n: int = 5) -> list[dict[str, Any]]:
        if not candidates:
            return []

        pairs = [(query, str(c.get("full_doc_text", ""))) for c in candidates]
        scores = self.model.predict(pairs)

        rescored: list[dict[str, Any]] = []
        for candidate, score in zip(candidates, scores):
            updated = dict(candidate)
            updated["dense_score"] = float(candidate.get("score", 0.0))
            updated["rerank_score"] = float(score)
            updated["score"] = float(score)
            rescored.append(updated)

        rescored.sort(key=lambda x: x["rerank_score"], reverse=True)

        for i, row in enumerate(rescored, start=1):
            row["rank"] = i

        return rescored[:top_n]
