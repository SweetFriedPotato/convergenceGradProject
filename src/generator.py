from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import error, request


def _load_dotenv(dotenv_path: str | Path | None = None) -> None:
    path = Path(dotenv_path) if dotenv_path else Path(__file__).resolve().parents[1] / ".env"
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue

        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]

        os.environ.setdefault(key, value)


def _first_env(*names: str, default: str | None = None) -> str | None:
    for name in names:
        value = os.environ.get(name)
        if value:
            return value
    return default


def _extract_text_from_content(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
                continue
            if isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
                    continue
                if item.get("type") == "output_text" and isinstance(item.get("text"), str):
                    parts.append(str(item["text"]))
        return "\n".join(x.strip() for x in parts if x and x.strip()).strip()
    if isinstance(content, dict):
        text = content.get("text")
        if isinstance(text, str):
            return text.strip()
    return str(content).strip()


def build_llm_only_messages(question: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "당신은 조선 왕실 유물 디지털 도슨트 QA 보조 시스템입니다. "
                "질문에 한국어로 간결하고 정확하게 답하세요. "
                "모르는 내용은 추측을 줄이고, 불확실하면 그 점을 짧게 밝히세요."
            ),
        },
        {
            "role": "user",
            "content": f"질문: {question}\n\n한국어로 답변하세요.",
        },
    ]


def build_rag_messages(question: str, contexts: list[dict[str, Any]]) -> list[dict[str, str]]:
    context_blocks: list[str] = []
    for idx, ctx in enumerate(contexts, start=1):
        record_id = str(ctx.get("record_id", ""))
        title = str(ctx.get("title", ""))
        doc_text = str(ctx.get("full_doc_text", "")).strip()
        context_blocks.append(
            f"[문서 {idx}] record_id={record_id} | 작품명={title}\n{doc_text}"
        )

    joined_context = "\n\n".join(context_blocks)
    return [
        {
            "role": "system",
            "content": (
                "당신은 조선 왕실 유물 디지털 도슨트 QA 보조 시스템입니다. "
                "반드시 제공된 문맥을 우선 근거로 사용해 한국어로 답하세요. "
                "문맥에 없는 내용을 단정적으로 지어내지 말고, 문맥에서 확인되는 범위만 설명하세요."
            ),
        },
        {
            "role": "user",
            "content": (
                f"질문: {question}\n\n"
                f"참고 문맥:\n{joined_context}\n\n"
                "위 문맥을 바탕으로 한국어로 답변하세요."
            ),
        },
    ]


@dataclass
class GenerationResult:
    answer: str
    token_usage: dict[str, Any]
    model_name: str


class OpenAICompatibleGenerator:
    def __init__(
        self,
        model_name: str,
        base_url: str,
        api_key: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 512,
        timeout_sec: float = 120.0,
    ) -> None:
        self.model_name = model_name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout_sec = timeout_sec

    @classmethod
    def from_env(cls) -> "OpenAICompatibleGenerator":
        _load_dotenv()

        model_name = _first_env("LLM_MODEL", "OPENAI_MODEL")
        if not model_name:
            raise RuntimeError(
                "Missing generation model name. Set LLM_MODEL or OPENAI_MODEL in the environment or .env."
            )

        base_url = _first_env("LLM_BASE_URL", "OPENAI_BASE_URL", default="https://api.openai.com/v1")
        api_key = _first_env("LLM_API_KEY", "OPENAI_API_KEY")
        temperature = float(_first_env("LLM_TEMPERATURE", default="0.2") or "0.2")
        max_tokens = int(_first_env("LLM_MAX_TOKENS", default="512") or "512")
        timeout_sec = float(_first_env("LLM_TIMEOUT_SEC", default="120") or "120")

        return cls(
            model_name=model_name,
            base_url=base_url,
            api_key=api_key,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout_sec=timeout_sec,
        )

    def generate(self, messages: list[dict[str, str]]) -> GenerationResult:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
        }
        if self.model_name.startswith("gpt-5"):
            payload["max_completion_tokens"] = self.max_tokens
        else:
            payload["max_tokens"] = self.max_tokens

        body = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = request.Request(url=url, data=body, headers=headers, method="POST")
        try:
            with request.urlopen(req, timeout=self.timeout_sec) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except error.HTTPError as exc:  # pragma: no cover - network/runtime path
            error_body = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Generation request failed: status={exc.code} body={error_body}") from exc
        except error.URLError as exc:  # pragma: no cover - network/runtime path
            raise RuntimeError(f"Generation request failed: {exc}") from exc

        choices = data.get("choices", [])
        if not choices:
            raise RuntimeError(f"Generation response missing choices: {data}")

        message = choices[0].get("message", {})
        answer = _extract_text_from_content(message.get("content", ""))
        usage = data.get("usage", {})

        return GenerationResult(
            answer=answer,
            token_usage=usage if isinstance(usage, dict) else {},
            model_name=self.model_name,
        )
