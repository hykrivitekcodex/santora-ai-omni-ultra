"""Inference clients for Ollama, vLLM/OpenAI-compatible APIs, and offline fallback."""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

from .config import AppConfig
from .prompts import offline_response_prompt


def _history_to_prompt(messages: list[dict[str, str]]) -> str:
    return "\n".join(f"{m['role'].upper()}: {m['content']}" for m in messages)


class InferenceClient:
    def __init__(self, config: AppConfig):
        self.config = config

    def stream(
        self,
        provider: str,
        model: str,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        top_p: float = 0.9,
        max_tokens: int = 1200,
        images: list[str] | None = None,
        mode: str = "balanced",
    ) -> Iterator[str]:
        if self.config.offline_mode or provider == "offline":
            user_message = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
            yield offline_response_prompt(mode, "", user_message)
            return
        if provider == "ollama":
            yield from self._ollama_stream(model, messages, temperature, top_p, max_tokens, images=images)
            return
        if provider in {"vllm", "openai-compatible"}:
            yield from self._openai_stream(model, messages, temperature, top_p, max_tokens)
            return
        yield from self._openai_stream(model, messages, temperature, top_p, max_tokens)

    def _ollama_stream(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        top_p: float,
        max_tokens: int,
        images: list[str] | None = None,
    ) -> Iterator[str]:
        import httpx

        url = f"{self.config.ollama_base_url.rstrip('/')}/api/chat"
        ollama_messages: list[dict[str, Any]] = []
        for index, message in enumerate(messages):
            item: dict[str, Any] = {"role": message["role"], "content": message["content"]}
            if images and index == len(messages) - 1:
                item["images"] = images
            ollama_messages.append(item)
        payload = {
            "model": model,
            "messages": ollama_messages,
            "stream": True,
            "options": {"temperature": temperature, "top_p": top_p, "num_predict": max_tokens},
        }
        try:
            with httpx.stream("POST", url, json=payload, timeout=120.0) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    chunk = data.get("message", {}).get("content", "")
                    if chunk:
                        yield chunk
                    if data.get("done"):
                        break
        except Exception as exc:
            prompt = _history_to_prompt(messages[-4:])
            yield (
                f"[Offline fallback: Ollama was not reachable at {url}: {exc}]\n\n"
                + offline_response_prompt("balanced", "", prompt)
            )

    def _openai_stream(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        top_p: float,
        max_tokens: int,
    ) -> Iterator[str]:
        import httpx

        url = f"{self.config.openai_base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.config.openai_api_key}"}
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p,
            "max_tokens": max_tokens,
            "stream": True,
        }
        try:
            with httpx.stream("POST", url, headers=headers, json=payload, timeout=120.0) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    raw = line.removeprefix("data: ").strip()
                    if raw == "[DONE]":
                        break
                    data = json.loads(raw)
                    delta = data.get("choices", [{}])[0].get("delta", {})
                    chunk = delta.get("content", "")
                    if chunk:
                        yield chunk
        except Exception as exc:
            prompt = _history_to_prompt(messages[-4:])
            yield (
                f"[Offline fallback: OpenAI-compatible endpoint was not reachable at {url}: {exc}]\n\n"
                + offline_response_prompt("balanced", "", prompt)
            )
