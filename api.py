"""FastAPI wrapper for Santora Omni 7.8.9."""

from __future__ import annotations

import json
import time
import uuid
from typing import Any, Literal

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from santora.config import AppConfig
from santora.runtime import SantoraRuntime


CONFIG = AppConfig()
RUNTIME = SantoraRuntime(CONFIG)
app = FastAPI(title=CONFIG.app_name, version="7.8.9")


class ChatRequest(BaseModel):
    message: str
    session_id: str = "api"
    mode: str = "auto"
    personas: list[str] = Field(default_factory=list)
    provider: str | None = None
    model: str | None = None
    temperature: float = 0.7
    top_p: float = 0.9
    max_tokens: int = 1200
    allow_code_execution: bool = False


class OpenAIMessage(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str


class OpenAIChatRequest(BaseModel):
    model: str = CONFIG.default_model
    messages: list[OpenAIMessage]
    stream: bool = False
    temperature: float = 0.7
    top_p: float = 0.9
    max_tokens: int = 1200
    session_id: str = "openai-compatible"


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "name": CONFIG.app_name}


@app.post("/chat")
def chat(req: ChatRequest) -> dict[str, Any]:
    final = ""
    debug: dict[str, Any] = {}
    for final, debug in RUNTIME.respond_stream(
        session_id=req.session_id,
        user_message=req.message,
        selected_mode=req.mode,
        selected_personas=req.personas,
        provider=req.provider,
        model=req.model,
        temperature=req.temperature,
        top_p=req.top_p,
        max_tokens=req.max_tokens,
        allow_code_execution=req.allow_code_execution,
    ):
        pass
    return {"message": final, "debug": debug}


def _sse(data: dict[str, Any]) -> str:
    return "data: " + json.dumps(data, ensure_ascii=True) + "\n\n"


@app.post("/v1/chat/completions")
def openai_chat(req: OpenAIChatRequest):
    user_message = next((m.content for m in reversed(req.messages) if m.role == "user"), "")
    completion_id = f"chatcmpl-santora-{uuid.uuid4().hex[:12]}"
    created = int(time.time())

    if req.stream:
        def event_stream():
            previous = ""
            for partial, _debug in RUNTIME.respond_stream(
                session_id=req.session_id,
                user_message=user_message,
                selected_mode="auto",
                provider="openai-compatible" if CONFIG.default_provider != "ollama" else CONFIG.default_provider,
                model=req.model,
                temperature=req.temperature,
                top_p=req.top_p,
                max_tokens=req.max_tokens,
            ):
                delta = partial[len(previous) :] if partial.startswith(previous) else partial
                previous = partial
                yield _sse(
                    {
                        "id": completion_id,
                        "object": "chat.completion.chunk",
                        "created": created,
                        "model": req.model,
                        "choices": [{"index": 0, "delta": {"content": delta}, "finish_reason": None}],
                    }
                )
            yield "data: [DONE]\n\n"

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    final = ""
    for final, _debug in RUNTIME.respond_stream(
        session_id=req.session_id,
        user_message=user_message,
        selected_mode="auto",
        provider="openai-compatible" if CONFIG.default_provider != "ollama" else CONFIG.default_provider,
        model=req.model,
        temperature=req.temperature,
        top_p=req.top_p,
        max_tokens=req.max_tokens,
    ):
        pass
    return {
        "id": completion_id,
        "object": "chat.completion",
        "created": created,
        "model": req.model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": final},
                "finish_reason": "stop",
            }
        ],
    }
