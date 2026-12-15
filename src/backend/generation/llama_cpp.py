import os
from typing import Any

import httpx

from .prompt import build_prompt

DEFAULT_BASE_URL = "http://127.0.0.1:8080/v1"


class GenerationError(Exception):
    pass


def generate_answer(question: str, passages: list[dict[str, Any]]) -> str:
    base_url = (os.getenv("LLAMA_CPP_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
    payload = {
        "model": os.getenv("LLAMA_CPP_MODEL") or "Qwen3.5",
        "messages": build_prompt(question, passages),
        "chat_template_kwargs": {"enable_thinking": False},
    }
    try:
        response = httpx.post(
            f"{base_url}/chat/completions", json=payload, timeout=120, trust_env=False
        )
        response.raise_for_status()
    except (httpx.HTTPError, httpx.InvalidURL) as exc:
        raise GenerationError(
            "llama.cpp request failed. Check LLAMA_CPP_BASE_URL and the server."
        ) from exc

    try:
        answer = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise GenerationError("Invalid chat response from llama.cpp.") from exc
    return answer.strip() if isinstance(answer, str) else ""
