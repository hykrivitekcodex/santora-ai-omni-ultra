"""Gradio web app for Santora Omni 7.8.9."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import gradio as gr

from santora.config import AppConfig
from santora.runtime import SantoraRuntime


CONFIG = AppConfig()
RUNTIME = SantoraRuntime(CONFIG)


CSS = """
body, .gradio-container { background: #0b0d10 !important; color: #f4f7fb !important; }
.santora-title { font-weight: 800; font-size: 28px; letter-spacing: 0; }
.santora-subtle { color: #9ca3af; }
.gradio-container button.primary { background: #14b8a6 !important; border-color: #14b8a6 !important; }
#chatbot { min-height: 520px; }
"""


def _new_session_id() -> str:
    return f"santora-{uuid.uuid4().hex[:10]}"


def _file_paths(files: Any) -> list[str]:
    if not files:
        return []
    if isinstance(files, str):
        return [files]
    paths: list[str] = []
    for item in files:
        if isinstance(item, str):
            paths.append(item)
        elif hasattr(item, "name"):
            paths.append(item.name)
        elif isinstance(item, dict) and item.get("path"):
            paths.append(item["path"])
    return paths


def _media_path(item: Any) -> str | None:
    if not item:
        return None
    if isinstance(item, str):
        return item
    if hasattr(item, "name"):
        return item.name
    if isinstance(item, dict):
        return item.get("path") or item.get("name")
    return None


def _append_user(message: str, history: list[dict[str, str]] | None) -> tuple[list[dict[str, str]], str]:
    history = list(history or [])
    clean = (message or "").strip()
    if clean:
        history.append({"role": "user", "content": clean})
    return history, ""


def _respond(
    history: list[dict[str, str]] | None,
    session_id: str,
    mode: str,
    personas: list[str],
    provider: str,
    model: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
    allow_code_execution: bool,
    image: Any,
    audio: Any,
    files: Any,
):
    history = list(history or [])
    if not history or history[-1].get("role") != "user":
        yield history, "{}", "{}"
        return
    user_message = history[-1]["content"]
    working_history = history + [{"role": "assistant", "content": ""}]
    debug_state: dict[str, Any] = {}
    for partial, debug_state in RUNTIME.respond_stream(
        session_id=session_id or _new_session_id(),
        user_message=user_message,
        selected_mode=mode,
        selected_personas=personas or [],
        image_path=_media_path(image),
        audio_path=_media_path(audio),
        files=_file_paths(files),
        provider=provider,
        model=model,
        temperature=float(temperature),
        top_p=float(top_p),
        max_tokens=int(max_tokens),
        allow_code_execution=bool(allow_code_execution),
    ):
        working_history[-1] = {"role": "assistant", "content": partial}
        yield working_history, json.dumps(debug_state.get("memory", {}), indent=2), json.dumps(debug_state, indent=2)


def _clear() -> tuple[list[dict[str, str]], str, str]:
    return [], "{}", "{}"


def _export_session(session_id: str) -> str:
    state = RUNTIME.memory.export_debug_state(session_id or "default")
    path = CONFIG.generated_dir / f"{session_id or 'default'}-memory.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=True), encoding="utf-8")
    return str(path)


def build_app() -> gr.Blocks:
    with gr.Blocks(title=CONFIG.app_name, theme=gr.themes.Soft(primary_hue="teal", neutral_hue="slate"), css=CSS) as demo:
        gr.HTML("<div class='santora-title'>Santora Omni 7.8.9</div>")
        session_id = gr.Textbox(value=_new_session_id(), label="Session", scale=1)
        chatbot = gr.Chatbot(label="Chat", type="messages", elem_id="chatbot", height=560, buttons=["copy", "copy_all"])
        with gr.Row():
            message = gr.Textbox(
                label="Message",
                placeholder="Ask, build, debug, plan, analyze, or create.",
                lines=4,
                scale=6,
            )
            send = gr.Button("Send", variant="primary", scale=1)
        with gr.Accordion("Controls", open=True):
            with gr.Row():
                mode = gr.Dropdown(
                    ["auto", "balanced", "creative", "technical", "empathetic", "coding", "planning", "safety"],
                    value="auto",
                    label="Cognition",
                    scale=1,
                )
                personas = gr.CheckboxGroup(
                    ["Mentor", "Hacker", "Designer", "Strategist", "Researcher"],
                    value=[],
                    label="Personas",
                    scale=2,
                )
            with gr.Row():
                provider = gr.Dropdown(["ollama", "vllm", "openai-compatible", "offline"], value=CONFIG.default_provider, label="Provider")
                model = gr.Textbox(value=CONFIG.default_model, label="Model")
                allow_code_execution = gr.Checkbox(value=False, label="Execute Python")
            with gr.Row():
                temperature = gr.Slider(0.0, 1.5, value=0.7, step=0.05, label="Temperature")
                top_p = gr.Slider(0.1, 1.0, value=0.9, step=0.05, label="Top P")
                max_tokens = gr.Slider(128, 4096, value=1200, step=64, label="Max Tokens")
        with gr.Accordion("Inputs", open=False):
            with gr.Row():
                image = gr.Image(label="Image", type="filepath", sources=["upload", "webcam", "clipboard"])
                audio = gr.Audio(label="Audio", type="filepath", sources=["upload", "microphone"])
            files = gr.File(label="Project Files", file_count="multiple", type="filepath")
        with gr.Accordion("State", open=False):
            with gr.Row():
                memory_json = gr.Code(label="Memory", language="json", value="{}")
                debug_json = gr.Code(label="Runtime", language="json", value="{}")
            with gr.Row():
                export_btn = gr.Button("Export Memory")
                export_path = gr.Textbox(label="Export")
                clear_btn = gr.Button("Clear")

        submit_event = send.click(_append_user, inputs=[message, chatbot], outputs=[chatbot, message], queue=False).then(
            _respond,
            inputs=[
                chatbot,
                session_id,
                mode,
                personas,
                provider,
                model,
                temperature,
                top_p,
                max_tokens,
                allow_code_execution,
                image,
                audio,
                files,
            ],
            outputs=[chatbot, memory_json, debug_json],
        )
        message.submit(_append_user, inputs=[message, chatbot], outputs=[chatbot, message], queue=False).then(
            _respond,
            inputs=[
                chatbot,
                session_id,
                mode,
                personas,
                provider,
                model,
                temperature,
                top_p,
                max_tokens,
                allow_code_execution,
                image,
                audio,
                files,
            ],
            outputs=[chatbot, memory_json, debug_json],
        )
        clear_btn.click(_clear, outputs=[chatbot, memory_json, debug_json], cancels=[submit_event])
        export_btn.click(_export_session, inputs=session_id, outputs=export_path)
    return demo


if __name__ == "__main__":
    auth = None
    if CONFIG.auth_token:
        auth = ("santora", CONFIG.auth_token)
    build_app().queue(default_concurrency_limit=8).launch(
        server_name=CONFIG.host,
        server_port=CONFIG.port,
        share=CONFIG.share,
        auth=auth,
        show_api=False,
    )
