from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any, Iterable

import pandas as pd


SYSTEM_PATHS = {
    "llm_only": "artifacts/generation/final_dev_llm_only.jsonl",
    "always_rag_dense": "artifacts/generation/final_dev_always_rag_dense.jsonl",
    "always_rag_rerank": "artifacts/generation/final_dev_always_rag_rerank.jsonl",
    "router": "artifacts/generation/final_dev_router.jsonl",
}

STOPWORDS = {
    "그리고",
    "또는",
    "또한",
    "대한",
    "대해",
    "중심",
    "함께",
    "설명",
    "정리",
    "비교",
    "작품",
    "유물",
    "계열",
    "질문",
    "답변",
    "문맥",
    "문서",
    "기준",
    "해설",
    "형식",
    "특징",
    "대표",
    "핵심",
    "허용",
    "가능",
    "언급",
    "포함",
    "record",
    "records",
}

KOREAN_SUFFIXES = (
    "으로서",
    "으로는",
    "에서는",
    "에게는",
    "이라는",
    "라고",
    "이며",
    "에서",
    "에게",
    "으로",
    "에는",
    "이다",
    "이고",
    "한다",
    "하며",
    "처럼",
    "까지",
    "부터",
    "보다",
    "이다",
    "이다",
    "은",
    "는",
    "이",
    "가",
    "을",
    "를",
    "과",
    "와",
    "의",
    "에",
    "로",
    "도",
    "만",
)


def split_ids(raw_value: Any) -> list[str]:
    value = str(raw_value or "").strip()
    if not value:
        return []
    return [part.strip() for part in re.split(r"[,;|]", value) if part.strip()]


def normalize_text(text: Any) -> str:
    cleaned = str(text or "").lower()
    cleaned = re.sub(r"[*_`#>\[\]{}()]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def _normalize_token(token: str) -> str:
    token = token.lower().strip()
    for suffix in KOREAN_SUFFIXES:
        if len(token) > len(suffix) + 1 and token.endswith(suffix):
            token = token[: -len(suffix)]
            break
    return token


def extract_keywords(text: Any) -> set[str]:
    normalized = normalize_text(text)
    raw_tokens = re.findall(r"[0-9a-z가-힣]+", normalized)
    keywords: set[str] = set()
    for raw_token in raw_tokens:
        token = _normalize_token(raw_token)
        if len(token) < 2:
            continue
        if token.isdigit():
            continue
        if token in STOPWORDS:
            continue
        keywords.add(token)
    return keywords


def score_keyword_coverage(reference_text: str, answer: str) -> float:
    reference_keywords = extract_keywords(reference_text)
    if not reference_keywords:
        return 0.0
    answer_keywords = extract_keywords(answer)
    return len(reference_keywords & answer_keywords) / len(reference_keywords)


def score_gold_context_coverage(gold_ids: list[str], used_context_ids: list[str]) -> float:
    gold_set = set(str(x) for x in gold_ids)
    if not gold_set:
        return 0.0
    used_set = set(str(x) for x in used_context_ids)
    return len(gold_set & used_set) / len(gold_set)


def split_claims(answer: str) -> list[str]:
    cleaned = re.sub(r"\n+", ". ", str(answer or ""))
    parts = re.split(r"[.!?。！？]\s+|[.!?。！？]$|(?:\s+-\s+)", cleaned)
    claims = []
    for part in parts:
        stripped = part.strip(" -•\t\r\n")
        if len(stripped) >= 12:
            claims.append(stripped)
    return claims


def count_unsupported_claims(answer: str, support_text: str) -> tuple[int, int, float]:
    claims = split_claims(answer)
    support_keywords = extract_keywords(support_text)
    unsupported = 0
    supported_or_empty = 0
    for claim in claims:
        claim_keywords = extract_keywords(claim)
        if not claim_keywords:
            supported_or_empty += 1
            continue
        overlap = len(claim_keywords & support_keywords)
        overlap_ratio = overlap / len(claim_keywords)
        if overlap >= 2 or overlap_ratio >= 0.30:
            supported_or_empty += 1
        else:
            unsupported += 1

    total_claims = unsupported + supported_or_empty
    ratio = unsupported / total_claims if total_claims else 0.0
    return unsupported, total_claims, ratio


def score_relevancy(question: str, gold_reference: str, answer: str) -> float:
    question_keywords = extract_keywords(question)
    answer_keywords = extract_keywords(answer)
    if not answer_keywords:
        return 0.0
    q_overlap = len(question_keywords & answer_keywords) / len(question_keywords) if question_keywords else 0.0
    gold_overlap = score_keyword_coverage(gold_reference, answer)
    score = (0.55 * q_overlap) + (0.45 * gold_overlap)
    return min(1.0, score)


def score_correctness(gold_answer_coverage: float, relevancy: float, unsupported_ratio: float) -> float:
    if gold_answer_coverage >= 0.60 and relevancy >= 0.45 and unsupported_ratio <= 0.35:
        return 1.0
    if gold_answer_coverage >= 0.35 and relevancy >= 0.30 and unsupported_ratio <= 0.60:
        return 0.5
    return 0.0


def score_faithfulness(unsupported_ratio: float) -> float:
    return max(0.0, min(1.0, 1.0 - unsupported_ratio))


def load_truth_rows(truth_csv_path: str | Path) -> dict[str, dict[str, Any]]:
    df = pd.read_csv(truth_csv_path).fillna("")
    truth_rows: dict[str, dict[str, Any]] = {}
    for row in df.to_dict(orient="records"):
        question_id = str(row["question_id"])
        row["gold_record_ids_list"] = split_ids(row.get("gold_record_ids", ""))
        truth_rows[question_id] = row
    return truth_rows


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows = []
    with Path(path).open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def evaluate_generation_row(system: str, truth: dict[str, Any], generated: dict[str, Any]) -> dict[str, Any]:
    answer = str(generated.get("answer", "") or "")
    used_context_ids = [str(x) for x in generated.get("used_context_ids", [])]
    used_context_texts = [str(x) for x in generated.get("used_context_texts", [])]
    gold_ids = [str(x) for x in truth.get("gold_record_ids_list", [])]

    gold_reference = "\n".join(
        str(truth.get(field, "") or "")
        for field in ["gold_answer", "acceptable_answer_notes", "evidence_text"]
    )
    support_text = "\n".join(used_context_texts + [gold_reference])

    gold_coverage_in_context = score_gold_context_coverage(gold_ids, used_context_ids)
    gold_coverage_in_answer = score_keyword_coverage(gold_reference, answer)
    relevancy = score_relevancy(str(truth.get("question", "")), gold_reference, answer)
    unsupported_claims, total_claims, unsupported_ratio = count_unsupported_claims(answer, support_text)
    faithfulness = score_faithfulness(unsupported_ratio)
    correctness = score_correctness(gold_coverage_in_answer, relevancy, unsupported_ratio)

    notes = (
        "heuristic_eval; "
        f"gold_answer_keyword_coverage={gold_coverage_in_answer:.3f}; "
        f"unsupported_claim_ratio={unsupported_ratio:.3f}; "
        f"total_claims={total_claims}"
    )

    return {
        "system": system,
        "question_id": str(truth.get("question_id", generated.get("question_id", ""))),
        "question": str(truth.get("question", generated.get("question", ""))),
        "question_type": str(truth.get("question_type", generated.get("question_type", ""))),
        "user_role": str(truth.get("user_role", "")),
        "route": str(generated.get("route", "")),
        "model_name": str(generated.get("model_name", "")),
        "answer": answer,
        "gold_record_ids": ",".join(gold_ids),
        "used_context_ids": ",".join(used_context_ids),
        "latency_sec": float(generated.get("latency_sec", 0.0) or 0.0),
        "correctness": correctness,
        "faithfulness": faithfulness,
        "relevancy": relevancy,
        "gold_coverage_in_context": gold_coverage_in_context,
        "gold_coverage_in_answer": gold_coverage_in_answer,
        "unsupported_claims": unsupported_claims,
        "unsupported_claim_ratio": unsupported_ratio,
        "claim_count": total_claims,
        "gold_count": len(gold_ids),
        "gold_group": "single_gold" if len(gold_ids) == 1 else "multi_gold",
        "needs_manual_review": str(truth.get("needs_manual_review", "")),
        "notes": notes,
    }


def evaluate_all(
    truth_rows: dict[str, dict[str, Any]],
    generation_paths: dict[str, str | Path],
) -> list[dict[str, Any]]:
    evaluated: list[dict[str, Any]] = []
    truth_ids = set(truth_rows)
    for system, path in generation_paths.items():
        generated_rows = load_jsonl(path)
        seen_ids = set()
        for generated in generated_rows:
            question_id = str(generated.get("question_id", ""))
            seen_ids.add(question_id)
            if question_id not in truth_rows:
                raise ValueError(f"{path} has unknown question_id: {question_id}")
            evaluated.append(evaluate_generation_row(system, truth_rows[question_id], generated))

        missing = sorted(truth_ids - seen_ids)
        if missing:
            raise ValueError(f"{path} is missing question_ids: {missing}")
    return evaluated


def _average(rows: list[dict[str, Any]], field: str) -> float:
    values = [float(row[field]) for row in rows if row.get(field) not in ("", None)]
    return mean(values) if values else 0.0


def aggregate_rows(rows: list[dict[str, Any]], group_fields: Iterable[str]) -> list[dict[str, Any]]:
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    fields = list(group_fields)
    for row in rows:
        key = tuple(row.get(field, "") for field in fields)
        grouped[key].append(row)

    output = []
    for key, group in sorted(grouped.items(), key=lambda item: tuple(str(x) for x in item[0])):
        out = {field: value for field, value in zip(fields, key)}
        out.update(
            {
                "count": len(group),
                "avg_correctness": _average(group, "correctness"),
                "avg_faithfulness": _average(group, "faithfulness"),
                "avg_relevancy": _average(group, "relevancy"),
                "avg_latency_sec": _average(group, "latency_sec"),
                "avg_gold_coverage_in_context": _average(group, "gold_coverage_in_context"),
                "avg_gold_coverage_in_answer": _average(group, "gold_coverage_in_answer"),
                "avg_unsupported_claims": _average(group, "unsupported_claims"),
            }
        )
        output.append(out)
    return output


def build_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    router_rows = [row for row in rows if row["system"] == "router"]
    manual_review_rows = [row for row in rows if str(row.get("needs_manual_review", "")).lower() == "yes"]

    return {
        "metric_definitions": {
            "correctness": (
                "Heuristic 0/0.5/1 score based on gold-answer keyword coverage, relevancy, "
                "and unsupported-claim ratio. 1 requires coverage>=0.60, relevancy>=0.45, "
                "unsupported_ratio<=0.35; 0.5 requires coverage>=0.35, relevancy>=0.30, "
                "unsupported_ratio<=0.60."
            ),
            "faithfulness": (
                "1 - unsupported_claim_ratio. Claims are answer sentence-like units. A claim is treated as "
                "supported when its keywords overlap enough with used contexts plus CSV gold answer/evidence. "
                "For llm_only, used context is empty, so support comes from CSV gold evidence/answer/notes."
            ),
            "relevancy": (
                "Weighted keyword overlap with the question and CSV gold reference "
                "(0.55 question overlap + 0.45 gold reference overlap)."
            ),
            "gold_coverage_in_context": "Fraction of CSV gold_record_ids present in used_context_ids.",
            "gold_coverage_in_answer": (
                "Keyword coverage of CSV gold_answer + acceptable_answer_notes + evidence_text in the generated answer."
            ),
            "unsupported_claims": (
                "Count of answer claim units with low keyword support from used context and/or CSV gold evidence."
            ),
        },
        "limitations": [
            "This is an automatic heuristic scaffold, not a final human-validated answer-quality judgment.",
            "Keyword overlap can under-credit paraphrases and over-credit answers that repeat gold terms without full reasoning.",
            "Faithfulness for llm_only is evaluated against CSV gold evidence/answer/notes because no retrieved context exists.",
            "Router latency is a reference metric because the router run reused cached baseline generations; it is not a clean end-to-end latency measurement.",
            "Prioritize correctness/faithfulness/relevancy patterns over latency in this stage.",
        ],
        "overall_by_system": aggregate_rows(rows, ["system"]),
        "by_type": aggregate_rows(rows, ["system", "question_type"]),
        "by_route": aggregate_rows(rows, ["system", "route"]),
        "by_role": aggregate_rows(rows, ["system", "user_role"]),
        "by_gold_group": aggregate_rows(rows, ["system", "gold_group"]),
        "router_route_distribution": dict(Counter(row["route"] for row in router_rows)),
        "needs_manual_review_yes": sorted(
            {
                row["question_id"]
                for row in manual_review_rows
            }
        ),
        "input_row_count": len(rows),
    }

