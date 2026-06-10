from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

from tqdm import tqdm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config
from src.evaluate_retrieval import load_eval_questions
from src.generator import OpenAICompatibleGenerator, build_llm_only_messages
from src.utils import ensure_dir

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run LLM Only baseline on an evaluation split")
    parser.add_argument("--config", default="configs/config.yaml", help="Path to config yaml")
    parser.add_argument(
        "--eval_path",
        default=None,
        help="Optional eval JSON path (default: config evaluation.eval_dev_path)",
    )
    parser.add_argument(
        "--split_name",
        default="dev",
        help="Split label to store in output rows (default: dev)",
    )
    parser.add_argument(
        "--output_path",
        default=None,
        help="Optional output JSONL path (default: artifacts/generation/llm_only_<split_name>.jsonl)",
    )
    args = parser.parse_args()

    cfg = Config.from_yaml(args.config)
    eval_path = Path(args.eval_path).resolve() if args.eval_path else cfg.path("evaluation", "eval_dev_path")
    artifact_dir = cfg.path("output", "artifact_dir")
    split_name = str(args.split_name)
    output_path = (
        Path(args.output_path)
        if args.output_path
        else artifact_dir / "generation" / f"llm_only_{split_name}.jsonl"
    )

    questions = load_eval_questions(eval_path)
    generator = OpenAICompatibleGenerator.from_env()

    LOGGER.info("Split: %s", split_name)
    LOGGER.info("Eval path: %s", eval_path)
    LOGGER.info("Model: %s", generator.model_name)
    LOGGER.info("Questions: %d", len(questions))

    rows: list[dict] = []
    for q in tqdm(questions, desc="llm_only"):
        started = time.perf_counter()
        result = generator.generate(build_llm_only_messages(q.question))
        latency_sec = time.perf_counter() - started

        rows.append(
            {
                "question_id": q.question_id,
                "question": q.question,
                "question_type": q.question_type,
                "route": "llm_only",
                "answer": result.answer,
                "used_context_ids": [],
                "used_context_texts": [],
                "latency_sec": latency_sec,
                "token_usage": result.token_usage,
                "model_name": result.model_name,
                "split": split_name,
            }
        )

    _write_jsonl(output_path, rows)
    LOGGER.info("Saved generation outputs to %s", output_path)


if __name__ == "__main__":
    main()
