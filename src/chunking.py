from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


@dataclass
class ChunkStats:
    total_records: int
    total_chunks: int
    split_mode: str


def build_record_aware_chunks(corpus_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    chunks = corpus_df.copy()
    chunks["chunk_id"] = chunks["record_id"].astype(str) + "__0"
    chunks["chunk_text"] = chunks["doc_text"]

    stats = ChunkStats(
        total_records=len(corpus_df),
        total_chunks=len(chunks),
        split_mode="record_aware_no_split",
    )
    return chunks, asdict(stats)
