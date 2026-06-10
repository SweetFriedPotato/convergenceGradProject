from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any
import json


def contains_title_direct(question: str, titles: list[str]) -> bool:
    q = str(question)
    for title in titles:
        t = str(title).strip()
        if len(t) < 2:
            continue
        if t in q:
            return True
    return False


def estimate_token_count(text: str) -> int:
    cleaned = str(text).strip()
    if not cleaned:
        return 0
    return max(1, len(cleaned) // 4)


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


@dataclass
class RouterFeatures:
    question_type: str
    top1_similarity: float
    top1_top2_gap: float
    retrieved_context_length: int
    title_direct: int
    rerank_need_score: float


@dataclass
class RouterDecision:
    route: str
    router_score: float
    features: dict[str, Any]
    reason: str
    utility_scores: dict[str, float]


@dataclass
class UtilityRouter:
    version: str = "utility_v1"
    type_scores: dict[str, float] = field(
        default_factory=lambda: {
            "FACT": 0.70,
            "SEARCH": 0.95,
            "COMPARE": 0.85,
            "SUMMARY": 0.80,
            "MIXED": 0.90,
            "UNKNOWN": 0.65,
        }
    )
    llm_scores: dict[str, float] = field(
        default_factory=lambda: {
            "FACT": 0.30,
            "SEARCH": 0.05,
            "COMPARE": 0.05,
            "SUMMARY": 0.10,
            "MIXED": 0.05,
            "UNKNOWN": 0.20,
        }
    )
    rerank_type_needs: dict[str, float] = field(
        default_factory=lambda: {
            "FACT": 0.25,
            "SEARCH": 0.85,
            "COMPARE": 0.45,
            "SUMMARY": 0.70,
            "MIXED": 0.80,
            "UNKNOWN": 0.50,
        }
    )
    alpha: float = 0.50
    beta: float = 0.30
    eta: float = 0.20
    delta: float = 0.10
    mu: float = 0.30
    gamma: float = 0.02
    lambda_llm: float = 0.50
    gap_scale: float = 0.12
    context_budget_tokens: int = 900

    @classmethod
    def from_dict(cls, raw_config: dict[str, Any]) -> "UtilityRouter":
        allowed = {f.name for f in fields(cls)}
        payload = {k: v for k, v in raw_config.items() if k in allowed}
        return cls(**payload)

    @classmethod
    def from_json(cls, path: str | Path) -> "UtilityRouter":
        with Path(path).open("r", encoding="utf-8") as f:
            config = json.load(f)
        rules = config.get("router_rules", config)
        return cls.from_dict(rules)

    def export_rules(self) -> dict[str, Any]:
        return asdict(self)

    def feature_values(self, features: RouterFeatures) -> dict[str, float]:
        qtype = str(features.question_type or "UNKNOWN")
        type_score = float(self.type_scores.get(qtype, self.type_scores["UNKNOWN"]))
        llm_score = float(self.llm_scores.get(qtype, self.llm_scores["UNKNOWN"]))
        top1 = _clamp01(float(features.top1_similarity))
        gap = _clamp01(float(features.top1_top2_gap) / max(1e-9, float(self.gap_scale)))
        cost = _clamp01(float(features.retrieved_context_length) / max(1, self.context_budget_tokens))
        title = float(bool(features.title_direct))
        rerank_need = _clamp01(float(features.rerank_need_score))
        return {
            "T": type_score,
            "L": llm_score,
            "R": top1,
            "Gap": gap,
            "E": title,
            "C": cost,
            "M": rerank_need,
        }

    def utility_scores(self, features: RouterFeatures) -> dict[str, float]:
        values = self.feature_values(features)
        u_dense = (
            self.alpha * values["T"]
            + self.beta * values["R"]
            + self.eta * values["Gap"]
            + self.delta * values["E"]
            - self.gamma * values["C"]
        )
        u_rerank = (
            self.alpha * values["T"]
            + self.beta * (1.0 - values["Gap"])
            + self.mu * values["M"]
            - self.gamma * values["C"]
        )
        u_llm = self.lambda_llm * values["L"] - self.alpha * values["T"] - 0.05 * values["E"]
        return {
            "llm_only": float(u_llm),
            "rag_dense": float(u_dense),
            "rag_rerank": float(u_rerank),
        }

    def decide(self, features: RouterFeatures) -> RouterDecision:
        utilities = self.utility_scores(features)
        route_order = ["rag_dense", "rag_rerank", "llm_only"]
        route = max(route_order, key=lambda key: utilities[key])
        score = float(utilities[route])
        values = self.feature_values(features)
        reason = (
            f"max_utility_{route}; "
            f"U_llm={utilities['llm_only']:.4f}, "
            f"U_dense={utilities['rag_dense']:.4f}, "
            f"U_rerank={utilities['rag_rerank']:.4f}"
        )
        feature_payload = asdict(features)
        feature_payload.update({f"feature_{k}": v for k, v in values.items()})
        return RouterDecision(
            route=route,
            router_score=score,
            features=feature_payload,
            reason=reason,
            utility_scores=utilities,
        )


# Backward-compatible name for older scripts/imports. The implementation is now
# utility-score based rather than threshold-rule based.
HeuristicRouter = UtilityRouter


def build_router_features(
    question: str,
    question_type: str,
    dense_candidates: list[dict[str, Any]],
    context_top_k: int,
    titles: list[str],
) -> RouterFeatures:
    top1_similarity = float(dense_candidates[0]["score"]) if dense_candidates else 0.0
    top2_similarity = float(dense_candidates[1]["score"]) if len(dense_candidates) >= 2 else 0.0
    gap = max(0.0, top1_similarity - top2_similarity)

    selected_for_length = dense_candidates[:context_top_k]
    joined_context = "\n\n".join(str(row.get("full_doc_text", "")) for row in selected_for_length)
    retrieved_context_length = estimate_token_count(joined_context)
    qtype = str(question_type or "UNKNOWN")
    base_rerank_need = UtilityRouter().rerank_type_needs.get(qtype, UtilityRouter().rerank_type_needs["UNKNOWN"])
    gap_norm = _clamp01(gap / UtilityRouter().gap_scale)
    broad_signal = 1.0 if any(token in str(question) for token in ["찾", "모두", "계열", "유물군", "공통", "요약", "비교"]) else 0.0
    rerank_need_score = _clamp01((0.55 * base_rerank_need) + (0.30 * (1.0 - gap_norm)) + (0.15 * broad_signal))

    return RouterFeatures(
        question_type=qtype,
        top1_similarity=top1_similarity,
        top1_top2_gap=gap,
        retrieved_context_length=retrieved_context_length,
        title_direct=int(contains_title_direct(question, titles)),
        rerank_need_score=rerank_need_score,
    )
