from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.utils import ensure_dir, load_json, save_json

ALLOWED_TYPES = {"FACT", "SEARCH", "COMPARE", "SUMMARY", "MIXED"}


def _contains_title(question: str, titles: list[str]) -> bool:
    q = str(question)
    for title in titles:
        t = str(title).strip()
        if len(t) < 2:
            continue
        if t in q:
            return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile retrieval evaluation set distribution")
    parser.add_argument("--eval_path", default="data/eval/retrieval_eval_questions.json")
    parser.add_argument("--corpus_path", default="artifacts/corpus/corpus.csv")
    parser.add_argument("--output_path", default="artifacts/evaluation/evalset_profile.json")
    args = parser.parse_args()

    eval_path = Path(args.eval_path)
    corpus_path = Path(args.corpus_path)
    output_path = Path(args.output_path)

    rows = load_json(eval_path)
    total = len(rows)
    type_counter = Counter([str(r.get("question_type", "UNKNOWN")) for r in rows])

    gold_counts = [len(list(map(str, r.get("gold_record_ids", [])))) for r in rows]
    multi_gold_count = sum(1 for c in gold_counts if c >= 2)
    avg_gold_count = (sum(gold_counts) / total) if total else 0.0

    unknown_types = [t for t in type_counter if t not in ALLOWED_TYPES]

    title_direct_count = 0
    if corpus_path.exists():
        df = pd.read_csv(corpus_path)
        titles = [str(x) for x in df["title"].dropna().unique().tolist()]
        title_direct_count = sum(1 for r in rows if _contains_title(str(r.get("question", "")), titles))

    profile = {
        "total_questions": total,
        "type_counts": dict(type_counter),
        "type_ratios": {k: (v / total if total else 0.0) for k, v in type_counter.items()},
        "unknown_types": unknown_types,
        "multi_gold_question_count": multi_gold_count,
        "multi_gold_ratio": (multi_gold_count / total if total else 0.0),
        "average_gold_count": avg_gold_count,
        "title_direct_question_count": title_direct_count,
        "title_direct_ratio": (title_direct_count / total if total else 0.0),
    }

    ensure_dir(output_path.parent)
    save_json(output_path, profile)

    print(json.dumps(profile, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
