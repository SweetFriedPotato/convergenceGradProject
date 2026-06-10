from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config
from src.embedder import TextEmbedder
from src.evaluate_retrieval import load_eval_questions
from src.index_builder import IndexBuilder
from src.retriever import DenseRetriever
from src.router import UtilityRouter, build_router_features
from src.utils import ensure_dir


ROUTE_TO_SYSTEM = {
    "llm_only": "llm_only",
    "rag_dense": "always_rag_dense",
    "rag_rerank": "always_rag_rerank",
}


def _load_model_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _write_json(path: Path, obj: dict[str, Any]) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def _objective(row: pd.Series, latency_weight: float) -> float:
    return (
        float(row["correctness"])
        + 0.5 * float(row["faithfulness"])
        + 0.25 * float(row["relevancy"])
        - latency_weight * float(row["latency_sec"])
    )


def _format_dist(counter: Counter[str]) -> str:
    return json.dumps(dict(counter), ensure_ascii=False, sort_keys=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Dev-only utility router grid calibration.")
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--model_config", default="configs/model_config.yaml")
    parser.add_argument(
        "--eval_path",
        default="artifacts/question_audit/questions_final_official_dev_eval.json",
        help="Official dev eval JSON only. Do not pass test here.",
    )
    parser.add_argument(
        "--dev_eval_per_question",
        default="artifacts/evaluation/answer_eval_per_question_router_v2.csv",
        help="Official dev answer-eval scaffold containing baseline systems.",
    )
    parser.add_argument(
        "--output_config",
        default="artifacts/generation/router_utility_config.json",
    )
    parser.add_argument(
        "--output_csv",
        default="artifacts/evaluation/router_utility_dev_calibration.csv",
    )
    parser.add_argument(
        "--output_summary",
        default="artifacts/evaluation/router_utility_dev_calibration_summary.md",
    )
    parser.add_argument("--latency_weight", type=float, default=0.0)
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    model_cfg = _load_model_config(args.model_config)
    artifact_dir = cfg.path("output", "artifact_dir")
    eval_path = Path(args.eval_path)
    dev_eval_path = Path(args.dev_eval_per_question)

    if "test" in str(eval_path).lower() or "test" in str(dev_eval_path).lower():
        raise ValueError("Utility calibration must not read test files.")

    model_name = cfg.get("embedding", "model_name")
    use_prefix = bool(cfg.get("embedding", "use_prefix", default=True))
    normalize = bool(cfg.get("embedding", "normalize", default=True))
    batch_size = int(cfg.get("embedding", "batch_size", default=32))
    retrieval_top_k = int(cfg.get("retrieval", "top_k", default=5))

    rerank_cfg = model_cfg.get("rerank", {})
    dense_top_k = int(rerank_cfg.get("dense_top_k", 20))
    context_top_k = int(rerank_cfg.get("rerank_top_n", retrieval_top_k))

    safe_embedder_name = model_name.replace("/", "_")
    index_path = artifact_dir / "index" / f"{safe_embedder_name}_faiss.index"
    metadata_path = artifact_dir / "index" / "metadata.json"

    embedder = TextEmbedder(
        model_name=model_name,
        use_prefix=use_prefix,
        normalize_embeddings=normalize,
        batch_size=batch_size,
    )
    index, metadata_df = IndexBuilder.load(index_path=index_path, metadata_path=metadata_path)
    retriever = DenseRetriever(embedder=embedder, index=index, metadata_df=metadata_df)
    titles = [str(x) for x in metadata_df["title"].dropna().astype(str).tolist()]
    questions = load_eval_questions(eval_path)

    features_by_qid = {}
    for q in questions:
        dense_candidates = retriever.search(q.question, top_k=max(dense_top_k, context_top_k, 2))
        features_by_qid[q.question_id] = build_router_features(
            question=q.question,
            question_type=q.question_type,
            dense_candidates=dense_candidates,
            context_top_k=context_top_k,
            titles=titles,
        )

    eval_df = pd.read_csv(dev_eval_path).fillna("")
    baseline_df = eval_df[eval_df["system"].isin(ROUTE_TO_SYSTEM.values())].copy()
    baseline_df["objective"] = baseline_df.apply(lambda row: _objective(row, args.latency_weight), axis=1)
    score_by_qid_system = {
        (str(row["question_id"]), str(row["system"])): row
        for _, row in baseline_df.iterrows()
    }

    grid = {
        "alpha": [0.4, 0.5, 0.6],
        "beta": [0.2, 0.3, 0.4],
        "eta": [0.1, 0.2],
        "delta": [0.0, 0.1],
        "mu": [0.2, 0.3, 0.4],
        "gamma": [0.0, 0.02, 0.05],
    }

    rows = []
    best_row = None
    best_router = None
    for alpha, beta, eta, delta, mu, gamma in product(
        grid["alpha"], grid["beta"], grid["eta"], grid["delta"], grid["mu"], grid["gamma"]
    ):
        router = UtilityRouter(
            version="utility_v1_dev_calibration_candidate",
            alpha=alpha,
            beta=beta,
            eta=eta,
            delta=delta,
            mu=mu,
            gamma=gamma,
        )
        route_counter: Counter[str] = Counter()
        selected_rows = []
        for q in questions:
            decision = router.decide(features_by_qid[q.question_id])
            system = ROUTE_TO_SYSTEM[decision.route]
            selected = score_by_qid_system[(q.question_id, system)]
            route_counter[decision.route] += 1
            selected_rows.append(selected)

        objective_values = [float(row["objective"]) for row in selected_rows]
        correctness_values = [float(row["correctness"]) for row in selected_rows]
        faithfulness_values = [float(row["faithfulness"]) for row in selected_rows]
        relevancy_values = [float(row["relevancy"]) for row in selected_rows]
        latency_values = [float(row["latency_sec"]) for row in selected_rows]
        out = {
            "alpha": alpha,
            "beta": beta,
            "eta": eta,
            "delta": delta,
            "mu": mu,
            "gamma": gamma,
            "lambda_llm": router.lambda_llm,
            "avg_objective": sum(objective_values) / len(objective_values),
            "avg_correctness": sum(correctness_values) / len(correctness_values),
            "avg_faithfulness": sum(faithfulness_values) / len(faithfulness_values),
            "avg_relevancy": sum(relevancy_values) / len(relevancy_values),
            "avg_latency_sec": sum(latency_values) / len(latency_values),
            "llm_only_count": route_counter.get("llm_only", 0),
            "rag_dense_count": route_counter.get("rag_dense", 0),
            "rag_rerank_count": route_counter.get("rag_rerank", 0),
            "route_distribution": _format_dist(route_counter),
        }
        rows.append(out)

        sort_key = (
            out["avg_objective"],
            out["avg_correctness"],
            out["avg_faithfulness"],
            -out["rag_rerank_count"],
            out["rag_dense_count"],
        )
        if best_row is None or sort_key > best_row["_sort_key"]:
            best_row = dict(out)
            best_row["_sort_key"] = sort_key
            best_router = router

    if best_row is None or best_router is None:
        raise RuntimeError("No calibration candidate was evaluated.")

    best_router.version = "utility_v1_dev_calibrated"
    best_row_public = {k: v for k, v in best_row.items() if k != "_sort_key"}
    calibration_df = pd.DataFrame(rows).sort_values(
        ["avg_objective", "avg_correctness", "avg_faithfulness"],
        ascending=[False, False, False],
    )
    ensure_dir(Path(args.output_csv).parent)
    calibration_df.to_csv(args.output_csv, index=False, encoding="utf-8-sig")

    selected_by_question = []
    final_counter: Counter[str] = Counter()
    for q in questions:
        decision = best_router.decide(features_by_qid[q.question_id])
        system = ROUTE_TO_SYSTEM[decision.route]
        selected = score_by_qid_system[(q.question_id, system)]
        final_counter[decision.route] += 1
        selected_by_question.append(
            {
                "question_id": q.question_id,
                "question_type": q.question_type,
                "route": decision.route,
                "system": system,
                "objective": float(selected["objective"]),
                "correctness": float(selected["correctness"]),
                "faithfulness": float(selected["faithfulness"]),
                "relevancy": float(selected["relevancy"]),
                "utility_scores": decision.utility_scores,
                "features": decision.features,
            }
        )

    config = {
        "summary": "Utility router config selected using official dev only. Test files were not read.",
        "router_rules": best_router.export_rules(),
        "utility_formula": {
            "U_dense": "alpha*T + beta*R + eta*Gap + delta*E - gamma*C",
            "U_rerank": "alpha*T + beta*(1-Gap) + mu*M - gamma*C",
            "U_llm": "lambda_llm*L - alpha*T - 0.05*E",
            "route": "argmax(U_llm, U_dense, U_rerank)",
        },
        "feature_definitions": {
            "T": "question-type RAG need score from type_scores",
            "R": "top1 dense similarity clamped to [0,1]",
            "Gap": "top1-top2 dense similarity gap normalized by gap_scale and clamped to [0,1]",
            "E": "1 when the question directly contains a corpus title, else 0",
            "C": "retrieved context length divided by context_budget_tokens and clamped to [0,1]",
            "M": "rerank_need_score computed from question type prior, low-gap signal, and broad/list-query lexical signal",
            "L": "question-type LLM-only allowance score from llm_scores",
        },
        "objective": "correctness + 0.5*faithfulness + 0.25*relevancy - latency_weight*latency_sec",
        "latency_weight": args.latency_weight,
        "selected_dev_result": best_row_public,
        "dev_route_distribution": dict(final_counter),
        "selected_by_question": selected_by_question,
        "source_files": {
            "dev_eval_json": str(eval_path),
            "dev_answer_eval_per_question": str(dev_eval_path),
            "config": args.config,
            "model_config": args.model_config,
        },
        "strict_note": "No test generation, test eval, or test question performance file was used for calibration.",
    }
    _write_json(Path(args.output_config), config)

    md = []
    md.append("# Utility Router Dev-Only Calibration")
    md.append("")
    md.append("This calibration used official dev only. Test generation/evaluation files were not read or used.")
    md.append("")
    md.append("## Final Utility Formula")
    md.append("")
    md.append("- `U_dense = alpha*T + beta*R + eta*Gap + delta*E - gamma*C`")
    md.append("- `U_rerank = alpha*T + beta*(1-Gap) + mu*M - gamma*C`")
    md.append("- `U_llm = lambda_llm*L - alpha*T - 0.05*E`")
    md.append("- Route = argmax over `llm_only`, `rag_dense`, `rag_rerank`.")
    md.append("")
    md.append("## Feature Definitions")
    md.append("")
    for key, value in config["feature_definitions"].items():
        md.append(f"- `{key}`: {value}")
    md.append("")
    md.append("## Selected Coefficients")
    md.append("")
    for key in ["alpha", "beta", "eta", "delta", "mu", "gamma", "lambda_llm"]:
        md.append(f"- `{key}`: {best_row_public[key]}")
    md.append("")
    md.append("## Dev Objective Result")
    md.append("")
    for key in ["avg_objective", "avg_correctness", "avg_faithfulness", "avg_relevancy", "avg_latency_sec"]:
        md.append(f"- `{key}`: {best_row_public[key]:.6f}")
    md.append(f"- route distribution: `{dict(final_counter)}`")
    md.append("")
    md.append("## Difference From Router V2")
    md.append("")
    md.append(
        "Router v2 used explicit threshold/rule branches by question type and retrieval signals. "
        "The utility router computes comparable route utilities for `llm_only`, `rag_dense`, and `rag_rerank`, "
        "then selects the route with the maximum utility. Coefficients were selected by dev-only objective search."
    )
    md.append("")
    md.append("## Test Isolation")
    md.append("")
    md.append("No test result, test answer evaluation, or test question performance information was used in this calibration.")
    Path(args.output_summary).write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Saved utility config: {args.output_config}")
    print(f"Saved calibration CSV: {args.output_csv}")
    print(f"Saved calibration summary: {args.output_summary}")
    print(f"Selected: {best_row_public}")


if __name__ == "__main__":
    main()
