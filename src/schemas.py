from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class RetrievalResult:
    rank: int
    score: float
    record_id: str
    title: str
    form_size: str
    technique: str
    description_preview: str
    full_doc_text: str


@dataclass
class EvalQuestion:
    question_id: str
    question: str
    question_type: str
    gold_record_ids: List[str]
    notes: str = ""
