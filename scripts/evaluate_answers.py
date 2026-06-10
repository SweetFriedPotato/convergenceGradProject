from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.answer_eval import SYSTEM_PATHS, aggregate_rows, build_summary, evaluate_all, load_truth_rows


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8-sig")


def _write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate official dev answer-generation outputs.")
    parser.add_argument(
        "--truth_csv",
        default="artifacts/question_audit/questions_final_dev.csv",
        help="Official answer/evidence truth CSV. This is the source of gold answers and evidence.",
    )
    parser.add_argument("--llm_only_path", default=SYSTEM_PATHS["llm_only"])
    parser.add_argument("--always_rag_dense_path", default=SYSTEM_PATHS["always_rag_dense"])
    parser.add_argument("--always_rag_rerank_path", default=SYSTEM_PATHS["always_rag_rerank"])
    parser.add_argument("--router_path", default=SYSTEM_PATHS["router"])
    parser.add_argument(
        "--per_question_output",
        default="artifacts/evaluation/answer_eval_per_question.csv",
    )
    parser.add_argument(
        "--summary_output",
        default="artifacts/evaluation/answer_eval_summary.json",
    )
    parser.add_argument(
        "--by_type_output",
        default="artifacts/evaluation/answer_eval_by_type.csv",
    )
    parser.add_argument(
        "--by_route_output",
        default="artifacts/evaluation/answer_eval_by_route.csv",
    )
    parser.add_argument(
        "--by_role_output",
        default="artifacts/evaluation/answer_eval_by_role.csv",
    )
    parser.add_argument(
        "--by_gold_group_output",
        default="artifacts/evaluation/answer_eval_by_gold_group.csv",
    )
    args = parser.parse_args()

    truth_rows = load_truth_rows(args.truth_csv)
    generation_paths = {
        "llm_only": args.llm_only_path,
        "always_rag_dense": args.always_rag_dense_path,
        "always_rag_rerank": args.always_rag_rerank_path,
        "router": args.router_path,
    }

    evaluated_rows = evaluate_all(truth_rows=truth_rows, generation_paths=generation_paths)
    summary = build_summary(evaluated_rows)
    summary["truth_source"] = args.truth_csv
    summary["generation_paths"] = generation_paths
    summary["outputs"] = {
        "per_question": args.per_question_output,
        "summary": args.summary_output,
        "by_type": args.by_type_output,
        "by_route": args.by_route_output,
        "by_role": args.by_role_output,
        "by_gold_group": args.by_gold_group_output,
    }

    _write_csv(Path(args.per_question_output), evaluated_rows)
    _write_json(Path(args.summary_output), summary)
    _write_csv(Path(args.by_type_output), aggregate_rows(evaluated_rows, ["system", "question_type"]))
    _write_csv(Path(args.by_route_output), aggregate_rows(evaluated_rows, ["system", "route"]))
    _write_csv(Path(args.by_role_output), aggregate_rows(evaluated_rows, ["system", "user_role"]))
    _write_csv(Path(args.by_gold_group_output), aggregate_rows(evaluated_rows, ["system", "gold_group"]))

    print(f"Truth source: {args.truth_csv}")
    for system, path in generation_paths.items():
        print(f"{system}: {path}")
    print(f"Evaluated rows: {len(evaluated_rows)}")
    print(f"Saved per-question CSV: {args.per_question_output}")
    print(f"Saved summary JSON: {args.summary_output}")


if __name__ == "__main__":
    main()
