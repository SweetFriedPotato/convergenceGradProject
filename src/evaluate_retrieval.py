from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

import pandas as pd

from .schemas import EvalQuestion
from .utils import load_json


def load_eval_questions(eval_path: str | Path) -> list[EvalQuestion]:
    raw = load_json(Path(eval_path))
    questions: list[EvalQuestion] = []
    for item in raw:
        questions.append(
            EvalQuestion(
                question_id=str(item["question_id"]),
                question=str(item["question"]),
                question_type=str(item.get("question_type", "UNKNOWN")),
                gold_record_ids=[str(x) for x in item.get("gold_record_ids", [])],
                notes=str(item.get("notes", "")),
            )
        )
    return questions


def evaluate_retrieval(
    retriever: Any,
    questions: list[EvalQuestion],
    ks: tuple[int, int, int] = (1, 3, 5),
) -> tuple[dict[str, float], dict[str, dict[str, float]], pd.DataFrame]:
    max_k = max(ks)
    recall_hits_any = {k: 0 for k in ks}
    recall_hits_all = {k: 0 for k in ks}
    gold_retrieved_ratio_sum = {k: 0.0 for k in ks}
    mrr_sum = 0.0
    detail_rows: list[dict[str, Any]] = []

    type_stats: dict[str, dict[str, Any]] = {}

    def _get_type_bucket(q_type: str) -> dict[str, Any]:
        if q_type not in type_stats:
            type_stats[q_type] = {
                "count": 0,
                "mrr_sum": 0.0,
                "recall_any": {k: 0 for k in ks},
                "coverage_all": {k: 0 for k in ks},
                "gold_ratio_sum": {k: 0.0 for k in ks},
            }
        return type_stats[q_type]

    for q in questions:
        results = retriever.search(q.question, top_k=max_k)
        predicted_ids = [r["record_id"] for r in results]
        predicted_scores = [float(r.get("score", 0.0)) for r in results]
        gold_set = set(q.gold_record_ids)
        gold_count = max(1, len(gold_set))

        q_type = q.question_type
        bucket = _get_type_bucket(q_type)
        bucket["count"] += 1

        for k in ks:
            topk_list = predicted_ids[:k]
            topk = set(topk_list)
            matched = gold_set.intersection(topk)
            matched_count = len(matched)

            hit_any = int(matched_count > 0)
            hit_all = int(gold_set.issubset(topk) if gold_set else False)
            matched_ratio = matched_count / gold_count

            recall_hits_any[k] += hit_any
            recall_hits_all[k] += hit_all
            gold_retrieved_ratio_sum[k] += matched_ratio

            bucket["recall_any"][k] += hit_any
            bucket["coverage_all"][k] += hit_all
            bucket["gold_ratio_sum"][k] += matched_ratio

        rr = 0.0
        for i, rid in enumerate(predicted_ids, start=1):
            if rid in gold_set:
                rr = 1.0 / i
                break
        mrr_sum += rr
        bucket["mrr_sum"] += rr

        row: dict[str, Any] = {
            **asdict(q),
            "retrieved_record_ids": predicted_ids,
            "retrieved_scores": predicted_scores,
            "reciprocal_rank": rr,
            "gold_count": len(gold_set),
        }

        for k in ks:
            topk = set(predicted_ids[:k])
            matched_count = len(gold_set.intersection(topk))
            row[f"gold_retrieved_at_{k}"] = matched_count
            row[f"gold_retrieved_ratio_at_{k}"] = matched_count / gold_count
            row[f"hit_at_{k}"] = int(matched_count > 0)
            row[f"all_gold_covered_at_{k}"] = int(gold_set.issubset(topk) if gold_set else False)

        detail_rows.append(row)

    n = len(questions) if questions else 1
    metrics: dict[str, float] = {f"recall@{k}": recall_hits_any[k] / n for k in ks}
    for k in ks:
        metrics[f"multi_gold_coverage@{k}"] = recall_hits_all[k] / n
        metrics[f"avg_gold_retrieved_ratio@{k}"] = gold_retrieved_ratio_sum[k] / n
    metrics["mrr"] = mrr_sum / n

    metrics_by_type: dict[str, dict[str, float]] = {}
    for q_type, bucket in type_stats.items():
        c = max(1, int(bucket["count"]))
        typed: dict[str, float] = {"question_count": float(bucket["count"]) }
        for k in ks:
            typed[f"recall@{k}"] = bucket["recall_any"][k] / c
            typed[f"multi_gold_coverage@{k}"] = bucket["coverage_all"][k] / c
            typed[f"avg_gold_retrieved_ratio@{k}"] = bucket["gold_ratio_sum"][k] / c
        typed["mrr"] = bucket["mrr_sum"] / c
        metrics_by_type[q_type] = typed

    details_df = pd.DataFrame(detail_rows)
    return metrics, metrics_by_type, details_df
