from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any


def _split_gold_ids(raw_value: str) -> list[str]:
    value = str(raw_value or "").strip()
    if not value:
        return []
    return [part.strip() for part in re.split(r"[,;|]", value) if part.strip()]


def _build_notes(row: dict[str, str]) -> str:
    note_fields = [
        "gold_answer",
        "acceptable_answer_notes",
        "evidence_text",
    ]
    parts = []
    for field in note_fields:
        value = str(row.get(field, "") or "").strip()
        if value:
            parts.append(f"{field}: {value}")
    return "\n".join(parts)


def convert_csv_to_eval_rows(input_csv: Path) -> list[dict[str, Any]]:
    with input_csv.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    eval_rows: list[dict[str, Any]] = []
    for row in rows:
        eval_rows.append(
            {
                "question_id": str(row["question_id"]).strip(),
                "question": str(row["question"]).strip(),
                "question_type": str(row.get("question_type", "UNKNOWN") or "UNKNOWN").strip(),
                "gold_record_ids": _split_gold_ids(str(row.get("gold_record_ids", ""))),
                "notes": _build_notes(row),
            }
        )
    return eval_rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert final question audit CSV files into the existing eval JSON schema."
    )
    parser.add_argument("--input_csv", required=True, help="Path to questions_final_dev.csv/test.csv")
    parser.add_argument("--output_json", required=True, help="Output eval JSON path")
    args = parser.parse_args()

    input_csv = Path(args.input_csv)
    output_json = Path(args.output_json)
    eval_rows = convert_csv_to_eval_rows(input_csv)

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w", encoding="utf-8") as f:
        json.dump(eval_rows, f, ensure_ascii=False, indent=2)

    print(f"Converted {len(eval_rows)} questions: {input_csv} -> {output_json}")


if __name__ == "__main__":
    main()
