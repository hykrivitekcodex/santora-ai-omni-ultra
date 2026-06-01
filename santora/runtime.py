"""Santora Omni orchestration runtime."""

from __future__ import annotations

import json
from collections.abc import Iterator

from .cognition import make_runtime_decision
from .config import AppConfig, ensure_runtime_dirs
from .inference import InferenceClient
from .memory import MemoryStore
from .multimodal import image_to_ollama_base64, summarize_files, summarize_image, transcribe_audio
from .prompts import build_system_prompt
from .safety import ethical_reflex, redact_secrets
from .tools import orchestrate_tools
from .types import AttachmentSummary, RuntimeDecision, SafetyDecision, ToolResult


class SantoraRuntime:
    """Coordinates cognition, memory, safety, tools, attachments, and inference."""

    def __init__(self, config: AppConfig | None = None):
        self.config = config or AppConfig()
        ensure_runtime_dirs(self.config)
        self.memory = MemoryStore(self.config.memory_path)
        self.inference = InferenceClient(self.config)

    def inspect_attachments(
        self,
        image_path: str | None = None,
        audio_path: str | None = None,
        files: list[str] | None = None,
    ) -> tuple[list[AttachmentSummary], list[str]]:
        summaries: list[AttachmentSummary] = []
        ollama_images: list[str] = []
        image_summary = summarize_image(image_path)
        if image_summary:
            summaries.append(image_summary)
            encoded = image_to_ollama_base64(image_path)
            if encoded:
                ollama_images.append(encoded)
        audio_summary = transcribe_audio(audio_path)
        if audio_summary:
            summaries.append(audio_summary)
        summaries.extend(summarize_files(files))
        return summaries, ollama_images

    def build_messages(
        self,
        session_id: str,
        user_message: str,
        decision: RuntimeDecision,
        safety: SafetyDecision,
        attachment_summaries: list[AttachmentSummary],
        tool_results: list[ToolResult],
    ) -> list[dict[str, str]]:
        memory_context = self.memory.get_memory_context(session_id)
        tool_context = "\n".join(f"[{r.name}] {r.content}" for r in tool_results)
        attachment_context = "\n".join(f"[{a.kind}] {a.summary}" for a in attachment_summaries)
        if attachment_context:
            tool_context = "\n".join(part for part in (tool_context, attachment_context) if part)
        if safety.severity != "low":
            tool_context = "\n".join(
                part
                for part in (
                    tool_context,
                    f"[ethical_reflex] {safety.rationale} {safety.safe_alternative}".strip(),
                )
                if part
            )
        system = build_system_prompt(
            decision.mode,
            personas=decision.personas,
            memory_context=memory_context,
            tool_context=tool_context,
        )
        history = self.memory.get_history(session_id, self.config.max_history_messages)
        return [{"role": "system", "content": system}, *history, {"role": "user", "content": user_message}]

    def respond_stream(
        self,
        session_id: str,
        user_message: str,
        selected_mode: str = "auto",
        selected_personas: list[str] | None = None,
        image_path: str | None = None,
        audio_path: str | None = None,
        files: list[str] | None = None,
        provider: str | None = None,
        model: str | None = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
        max_tokens: int = 1200,
        allow_code_execution: bool = False,
    ) -> Iterator[tuple[str, dict]]:
        session_id = session_id or "default"
        files = files or []
        attachment_summaries, ollama_images = self.inspect_attachments(image_path, audio_path, files)
        attachment_text = "\n".join(a.summary for a in attachment_summaries)
        enriched_message = "\n\n".join(part for part in (user_message.strip(), attachment_text) if part)
        decision = make_runtime_decision(
            enriched_message,
            selected_mode,
            selected_personas,
            has_image=bool(image_path),
            has_audio=bool(audio_path),
            has_files=bool(files),
        )
        safety = ethical_reflex(enriched_message)
        if self.config.redact_secrets:
            enriched_message = redact_secrets(enriched_message)
        tool_results = []
        if safety.allowed:
            tool_results = orchestrate_tools(
                decision.tool_names,
                enriched_message,
                self.config,
                allow_code_execution=allow_code_execution and self.config.enable_code_execution,
            )
        else:
            refusal = f"{safety.rationale}\n\n{ safety.safe_alternative }"
            debug = self._debug_state(session_id, decision, safety, attachment_summaries, tool_results)
            yield refusal, debug
            return
        self.memory.add_message(session_id, "user", enriched_message)
        messages = self.build_messages(session_id, enriched_message, decision, safety, attachment_summaries, tool_results)
        response = ""
        effective_provider = provider or self.config.default_provider
        for chunk in self.inference.stream(
            effective_provider,
            model or self.config.default_model,
            messages,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            images=ollama_images if effective_provider == "ollama" else None,
            mode=decision.mode,
        ):
            response += chunk
            yield response, self._debug_state(session_id, decision, safety, attachment_summaries, tool_results)
        self.memory.add_message(session_id, "assistant", response)
        self.memory.update_world_model_from_turn(session_id, decision.intent, enriched_message, response)
        yield response, self._debug_state(session_id, decision, safety, attachment_summaries, tool_results)

    def _debug_state(
        self,
        session_id: str,
        decision: RuntimeDecision,
        safety: SafetyDecision,
        attachments: list[AttachmentSummary],
        tools: list[ToolResult],
    ) -> dict:
        return {
            "decision": {
                "mode": decision.mode,
                "personas": decision.personas,
                "intent": decision.intent,
                "reasoning_style": decision.reasoning_style,
                "tool_names": decision.tool_names,
            },
            "safety": {
                "allowed": safety.allowed,
                "severity": safety.severity,
                "rationale": safety.rationale,
                "safe_alternative": safety.safe_alternative,
                "flags": safety.flags,
            },
            "attachments": [a.__dict__ for a in attachments],
            "tools": [t.__dict__ for t in tools],
            "memory": self.memory.export_debug_state(session_id),
        }

    def debug_json(self, session_id: str, debug_state: dict) -> str:
        return json.dumps(debug_state or self.memory.export_debug_state(session_id), indent=2, ensure_ascii=True)
