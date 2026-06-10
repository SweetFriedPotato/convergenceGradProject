from __future__ import annotations

import pandas as pd


def build_record_aware_corpus(df: pd.DataFrame) -> pd.DataFrame:
    corpus = df.copy()
    corpus["doc_text"] = corpus.apply(
        lambda row: (
            f"작품명: {row['title']}\n"
            f"형식·크기: {row['form_size']}\n"
            f"기법: {row['technique']}\n"
            f"작품해설: {row['description']}"
        ),
        axis=1,
    )
    return corpus[["record_id", "title", "form_size", "technique", "description", "doc_text"]]
