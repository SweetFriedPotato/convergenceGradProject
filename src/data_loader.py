from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from .utils import clean_text, normalize_colname

LOGGER = logging.getLogger(__name__)

MISSING_LITERALS = {"", "nan", "none", "null", "nat", "<na>", "n/a"}

TARGET_COLUMNS = {
    "record_id": ["번호", "record_id", "id", "recordid"],
    "title": ["작품명", "명칭", "title", "작품"],
    "form_size": ["형식·크기", "형식크기", "크기", "형식", "formsize"],
    "technique": ["기법", "재질", "기법재질", "technique"],
    "description": ["작품해설", "해설", "설명", "description"],
}


def _read_csv_with_fallback(csv_path: Path) -> pd.DataFrame:
    encodings = ["utf-8-sig", "utf-8", "cp949", "euc-kr"]
    last_error: Exception | None = None
    for enc in encodings:
        try:
            return pd.read_csv(csv_path, encoding=enc)
        except Exception as e:  # pragma: no cover - fallback path
            last_error = e
    raise RuntimeError(f"CSV load failed for {csv_path}: {last_error}")


def _match_column(actual_columns: list[str], candidates: list[str]) -> str | None:
    normalized = {c: normalize_colname(c) for c in actual_columns}
    candidate_norms = [normalize_colname(c) for c in candidates]

    for col, norm in normalized.items():
        if norm in candidate_norms:
            return col

    for col, norm in normalized.items():
        if any(cn in norm or norm in cn for cn in candidate_norms):
            return col

    return None


def _normalize_missing_literal(value: str) -> str:
    normalized = value.strip()
    if normalized.lower() in MISSING_LITERALS:
        return ""
    return normalized


def load_and_standardize_csv(csv_path: str | Path) -> pd.DataFrame:
    csv_path = Path(csv_path)
    df = _read_csv_with_fallback(csv_path)

    source_columns = list(df.columns)
    mapping: dict[str, str] = {}
    for target, candidates in TARGET_COLUMNS.items():
        matched = _match_column(source_columns, candidates)
        if matched is None:
            raise ValueError(f"Required column for '{target}' not found in {source_columns}")
        mapping[target] = matched

    standardized = pd.DataFrame()
    for target, src in mapping.items():
        standardized[target] = df[src].map(clean_text).map(_normalize_missing_literal)

    standardized = standardized.fillna("")
    standardized["record_id"] = standardized["record_id"].replace("", pd.NA)
    standardized["record_id"] = standardized["record_id"].fillna(
        pd.Series(range(1, len(standardized) + 1), index=standardized.index).astype(str)
    )
    standardized["record_id"] = standardized["record_id"].astype(str).str.strip()

    before_dedup = len(standardized)
    standardized = standardized.drop_duplicates(subset=["record_id"], keep="first").reset_index(drop=True)

    for col in ["title", "form_size", "technique", "description"]:
        missing_count = int((standardized[col].astype(str).str.strip() == "").sum())
        LOGGER.info("Missing values in %s: %d", col, missing_count)

    LOGGER.info("Loaded %d rows from CSV (%d rows after record_id de-duplication)", before_dedup, len(standardized))
    return standardized
