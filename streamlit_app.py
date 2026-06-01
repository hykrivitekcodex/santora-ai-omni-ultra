"""Streamlit UI for Santora Omni 7.8.9."""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any

import streamlit as st

from santora.config import AppConfig
from santora.legacy_core import (
    HierarchicalMemoryIndex,
    ProjectWorldModel,
    classify_dashboard_intent,
    dashboard_safety_scan,
    detect_dashboard_tool,
    persona_blend,
    roadmapping_report,
    secure_python_sandbox,
    update_world_model_json,
)
from santora.runtime import SantoraRuntime


APP_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = APP_DIR / "runtime" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


st.set_page_config(
    page_title="Santora Omni 7.8.9",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded",
)


CSS = """
<style>
:root {
  --bg: #080a0f;
  --panel: #10141d;
  --panel-2: #151b26;
  --line: rgba(255,255,255,.10);
  --text: #f7fafc;
  --muted: #9aa4b2;
  --teal: #14b8a6;
  --cyan: #22d3ee;
  --violet: #8b5cf6;
}
.stApp {
  background:
    radial-gradient(circle at 24% -10%, rgba(20,184,166,.18), transparent 28%),
    radial-gradient(circle at 95% 6%, rgba(139,92,246,.14), transparent 30%),
    var(--bg);
  color: var(--text);
}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
  display: none !important;
}
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0d1119 0%, #101622 100%);
  border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] * {
  color: var(--text);
}
.main .block-container {
  max-width: 1320px;
  padding-top: 1.2rem;
  padding-bottom: 6rem;
}
.santora-hero {
  border: 1px solid var(--line);
  border-radius: 18px;
  background: linear-gradient(135deg, rgba(16,20,29,.94), rgba(21,27,38,.88));
  padding: 18px 20px;
  box-shadow: 0 20px 60px rgba(0,0,0,.26);
}
.brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.brand-left {
  display: flex;
  align-items: center;
  gap: 14px;
}
.logo {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  background: linear-gradient(135deg, var(--teal), var(--cyan), var(--violet));
  color: #05070a;
  font-weight: 900;
  font-size: 27px;
  box-shadow: 0 16px 38px rgba(20,184,166,.20);
}
.brand-title {
  margin: 0;
  font-size: 1.45rem;
  font-weight: 820;
  letter-spacing: 0;
}
.brand-subtitle {
  color: var(--muted);
  margin-top: 2px;
  font-size: .92rem;
}
.status-pill, .mode-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,.05);
  color: var(--muted);
  font-size: .82rem;
}
.mode-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin: 16px 0 6px;
}
.mode-card {
  border: 1px solid var(--line);
  border-radius: 14px;
  background: rgba(255,255,255,.045);
  padding: 12px;
}
.mode-card strong {
  display: block;
  color: var(--text);
  margin-bottom: 3px;
}
.mode-card span {
  color: var(--muted);
  font-size: .82rem;
}
.quick-box {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 10px;
  background: rgba(255,255,255,.04);
}
.stChatMessage {
  border-radius: 16px;
  border: 1px solid rgba(255,255,255,.08);
  background: rgba(255,255,255,.035);
}
.stTextArea textarea {
  min-height: 112px !important;
}
.stButton button {
  border-radius: 11px;
  border: 1px solid var(--line);
}
.stButton button[kind="primary"] {
  background: linear-gradient(135deg, var(--teal), var(--cyan));
  color: #051013;
  border: 0;
  font-weight: 760;
}
code, pre {
  border-radius: 10px !important;
}
</style>
"""


MODE_LABELS = {
    "auto": "Auto",
    "balanced": "Omni 1.0",
    "coding": "Omni 2.0",
    "planning": "Omni 3.0",
    "creative": "Omni 4.0",
    "technical": "Technical",
    "empathetic": "Empathy",
    "safety": "Safety",
}


QUICK_PROMPTS = {
    "auto": [
        "Explain Santora Omni's architecture in simple terms.",
        "Help me improve this project plan.",
        "Turn a rough app idea into modules and milestones.",
    ],
    "coding": [
        "Debug a Python API and generate tests.",
        "Refactor a module for security and scalability.",
        "Create a microservice with Docker and docs.",
    ],
    "planning": [
        "Create a 30-day AI app roadmap with risks.",
        "Run a what-if plan for delaying launch by two weeks.",
        "Break a big vision into goals and micro-tasks.",
    ],
    "creative": [
        "Remix a car mod idea into a 3D brief and pitch.",
        "Generate three brand directions and pick one.",
        "Write a cinematic product story.",
    ],
}


@st.cache_resource(show_spinner=False)
def get_runtime() -> SantoraRuntime:
    return SantoraRuntime(AppConfig())


def init_state() -> None:
    st.session_state.setdefault("session_id", f"santora-{uuid.uuid4().hex[:10]}")
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("debug", {})
    st.session_state.setdefault("memory_json", "{}")
    st.session_state.setdefault("pending_prompt", "")
    st.session_state.setdefault("legacy_world_model", ProjectWorldModel().to_json())
    st.session_state.setdefault("legacy_memory_index", HierarchicalMemoryIndex())
    st.session_state.setdefault(
        "dashboard_status",
        {
            "cognitive_state": "Balanced Analytical",
            "tool": "None",
            "safety": "System clear",
            "persona_mix": "Balanced Assistant",
        },
    )


def save_upload(upload: Any) -> str | None:
    if not upload:
        return None
    safe_name = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in upload.name)
    path = UPLOAD_DIR / f"{int(time.time() * 1000)}_{safe_name}"
    path.write_bytes(upload.getbuffer())
    return str(path)


def split_uploads(uploaded_files: list[Any] | None) -> tuple[str | None, str | None, list[str]]:
    image_path: str | None = None
    audio_path: str | None = None
    file_paths: list[str] = []
    for upload in uploaded_files or []:
        saved = save_upload(upload)
        if not saved:
            continue
        content_type = (getattr(upload, "type", "") or "").lower()
        suffix = Path(saved).suffix.lower()
        if not image_path and (content_type.startswith("image/") or suffix in {".png", ".jpg", ".jpeg", ".webp"}):
            image_path = saved
        elif not audio_path and (content_type.startswith("audio/") or suffix in {".wav", ".mp3", ".m4a", ".ogg"}):
            audio_path = saved
        else:
            file_paths.append(saved)
    return image_path, audio_path, file_paths


def render_header(config: AppConfig) -> None:
    provider = st.session_state.get("provider", config.default_provider)
    model = st.session_state.get("model", config.default_model)
    st.markdown(
        f"""
        <div class="santora-hero">
          <div class="brand-row">
            <div class="brand-left">
              <div class="logo">S</div>
              <div>
                <h1 class="brand-title">Santora Omni 7.8.9</h1>
                <div class="brand-subtitle">Adaptive cognition, multimodal context, memory, tool orchestration, and safety reflexes.</div>
              </div>
            </div>
            <div class="status-pill">{provider} · {model}</div>
          </div>
          <div class="mode-grid">
            <div class="mode-card"><strong>Omni 1.0</strong><span>General reasoning and analysis</span></div>
            <div class="mode-card"><strong>Omni 2.0</strong><span>Code generation and debugging</span></div>
            <div class="mode-card"><strong>Omni 3.0</strong><span>Roadmaps, goals, risks</span></div>
            <div class="mode-card"><strong>Omni 4.0</strong><span>Creative builds and app-making</span></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(config: AppConfig) -> tuple[str, list[str], str, str, float, float, int, bool, list[Any]]:
    st.sidebar.markdown("### Santora AI")
    if st.sidebar.button("New conversation", use_container_width=True):
        st.session_state.session_id = f"santora-{uuid.uuid4().hex[:10]}"
        st.session_state.messages = []
        st.session_state.debug = {}
        st.session_state.memory_json = "{}"
        st.rerun()

    st.sidebar.text_input("Session", key="session_id")
    mode = st.sidebar.selectbox(
        "Mode",
        list(MODE_LABELS.keys()),
        format_func=lambda value: MODE_LABELS[value],
        index=0,
    )
    personas = st.sidebar.multiselect(
        "Personas",
        ["Mentor", "Hacker", "Designer", "Strategist", "Researcher"],
        default=[],
    )
    provider = st.sidebar.selectbox(
        "Provider",
        ["ollama", "vllm", "openai-compatible", "offline"],
        index=max(0, ["ollama", "vllm", "openai-compatible", "offline"].index(config.default_provider) if config.default_provider in ["ollama", "vllm", "openai-compatible", "offline"] else 0),
        key="provider",
    )
    model = st.sidebar.text_input("Model", value=config.default_model, key="model")

    with st.sidebar.expander("Generation", expanded=False):
        temperature = st.slider("Temperature", 0.0, 1.5, 0.7, 0.05)
        top_p = st.slider("Top P", 0.1, 1.0, 0.9, 0.05)
        max_tokens = st.slider("Max tokens", 128, 4096, 1200, 64)
        allow_code_execution = st.checkbox(
            "Execute Python",
            value=False,
            help="Requires SANTORA_ENABLE_CODE_EXECUTION=true and should only be used in a sandbox.",
        )

    with st.sidebar.expander("Multimodal inputs", expanded=True):
        uploaded_files = st.file_uploader(
            "Upload images, audio, or project files",
            accept_multiple_files=True,
            type=[
                "png",
                "jpg",
                "jpeg",
                "webp",
                "wav",
                "mp3",
                "m4a",
                "ogg",
                "py",
                "js",
                "ts",
                "tsx",
                "md",
                "txt",
                "json",
                "yaml",
                "yml",
                "toml",
                "html",
                "css",
            ],
        )

    with st.sidebar.expander("Memory", expanded=False):
        if st.button("Export memory", use_container_width=True):
            state = get_runtime().memory.export_debug_state(st.session_state.session_id)
            export_path = config.generated_dir / f"{st.session_state.session_id}-memory.json"
            export_path.parent.mkdir(parents=True, exist_ok=True)
            export_path.write_text(json.dumps(state, indent=2, ensure_ascii=True), encoding="utf-8")
            st.success(str(export_path))
        st.code(st.session_state.get("memory_json", "{}"), language="json")

    return mode, personas, provider, model, temperature, top_p, max_tokens, allow_code_execution, uploaded_files


def render_quick_prompts(mode: str) -> None:
    prompts = QUICK_PROMPTS.get(mode, QUICK_PROMPTS["auto"])
    cols = st.columns(len(prompts))
    for col, prompt in zip(cols, prompts):
        with col:
            if st.button(prompt, use_container_width=True):
                st.session_state.pending_prompt = prompt
                st.rerun()


def render_chat() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def render_dashboard_status() -> None:
    status = st.session_state.get("dashboard_status", {})
    cols = st.columns(4)
    cols[0].metric("Cognition", status.get("cognitive_state", "Balanced Analytical"))
    cols[1].metric("Tool", status.get("tool", "None"))
    cols[2].metric("Safety", status.get("safety", "System clear"))
    cols[3].metric("Persona", status.get("persona_mix", "Balanced Assistant"))


def stream_response(
    prompt: str,
    mode: str,
    personas: list[str],
    provider: str,
    model: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
    allow_code_execution: bool,
    uploaded_files: list[Any] | None,
) -> None:
    runtime = get_runtime()
    image_path, audio_path, file_paths = split_uploads(uploaded_files)
    safe, safety_message = dashboard_safety_scan(prompt)
    dashboard_tool, tool_thought = detect_dashboard_tool(prompt)
    st.session_state.legacy_world_model = update_world_model_json(st.session_state.legacy_world_model, prompt)
    st.session_state.legacy_memory_index.remember(prompt)
    st.session_state.dashboard_status = {
        "cognitive_state": classify_dashboard_intent(prompt),
        "tool": dashboard_tool,
        "safety": safety_message if safe else "Dashboard shield flagged request",
        "persona_mix": persona_blend({persona: 0.75 for persona in personas}),
    }
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        final = ""
        debug: dict[str, Any] = {}
        for partial, debug in runtime.respond_stream(
            session_id=st.session_state.session_id,
            user_message=prompt,
            selected_mode=mode,
            selected_personas=personas,
            image_path=image_path,
            audio_path=audio_path,
            files=file_paths,
            provider=provider,
            model=model,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            allow_code_execution=allow_code_execution,
        ):
            final = partial
            if tool_thought and final and not final.startswith("Autonomous thought:"):
                final = f"{tool_thought}\n\n{final}"
            placeholder.markdown(final + "|")
        placeholder.markdown(final or "_No response generated._")

    st.session_state.messages.append({"role": "assistant", "content": final})
    st.session_state.debug = debug
    st.session_state.memory_json = json.dumps(debug.get("memory", {}), indent=2, ensure_ascii=True)


def render_developer_suite() -> None:
    left, right = st.columns(2)
    with left:
        st.subheader("Secure Sandbox Compiler")
        code = st.text_area(
            "Python subset",
            value="for i in range(1, 5):\n    print(f'Compiling node: L{i}')",
            height=220,
        )
        if st.button("Virtual run execution", type="primary", use_container_width=True):
            st.code(secure_python_sandbox(code), language="text")
        st.caption("This demo runner is intentionally restricted. Keep production execution disabled unless it runs inside a real sandbox.")

    with right:
        st.subheader("Hierarchical Memory Indexer")
        query = st.text_input("Search L1 details, L2 milestones, or L3 macro themes")
        if st.button("Query memory", use_container_width=True):
            st.text(st.session_state.legacy_memory_index.query(query))
        st.subheader("Persistent World Model")
        st.session_state.legacy_world_model = st.text_area(
            "Active project JSON state",
            value=st.session_state.legacy_world_model,
            height=280,
        )


def render_scenario_planner() -> None:
    left, right = st.columns([1, 1.2])
    with left:
        st.subheader("Scenario Variables")
        scenario_name = st.text_input("Scenario name", value="Santora Enterprise Deployment")
        deadline = st.slider("Release deadline (months)", 1.0, 12.0, 3.0, 0.5)
        developers = st.number_input("Available software engineers", min_value=1, max_value=100, value=4)
        budget = st.number_input("Assigned budget USD", min_value=0.0, value=50000.0, step=1000.0)
    with right:
        st.subheader("Adaptive Roadmap")
        st.markdown(roadmapping_report(deadline, int(developers), float(budget), scenario_name))


def render_imported_codebase() -> None:
    imported_dir = APP_DIR / "data" / "imports" / "santora_omni_codebase"
    st.subheader("Imported Santora Codebase")
    if not imported_dir.exists():
        st.info("The imported codebase has not been copied into data/imports yet.")
        return
    files = sorted(path for path in imported_dir.rglob("*") if path.is_file())
    st.write(f"{len(files)} files imported from `C:/Users/91994/Downloads/santora_omni_codebase.zip`.")
    for path in files:
        rel = path.relative_to(imported_dir)
        with st.expander(str(rel), expanded=False):
            if path.suffix.lower() in {".py", ".md", ".txt", ".sh"} or path.name in {"Dockerfile", "Modelfile"}:
                language = "python" if path.suffix.lower() == ".py" else "text"
                st.code(path.read_text(encoding="utf-8", errors="replace")[:12000], language=language)
            else:
                st.write(f"{path.stat().st_size} bytes")


def main() -> None:
    init_state()
    config = AppConfig()
    st.markdown(CSS, unsafe_allow_html=True)
    mode, personas, provider, model, temperature, top_p, max_tokens, allow_code_execution, uploaded_files = render_sidebar(config)
    render_header(config)

    chat_tab, dev_tab, roadmap_tab, imports_tab = st.tabs(
        ["Cognitive Chat", "Developer Suite", "Scenario Planner", "Imported Codebase"]
    )

    with chat_tab:
        st.markdown("")
        render_dashboard_status()
        st.markdown("")
        render_quick_prompts(mode)
        st.markdown("")
        render_chat()

        prompt = st.chat_input("Ask, build, debug, plan, analyze, or create.")
        if st.session_state.pending_prompt:
            prompt = st.session_state.pending_prompt
            st.session_state.pending_prompt = ""

        if prompt:
            stream_response(
                prompt=prompt,
                mode=mode,
                personas=personas,
                provider=provider,
                model=model,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                allow_code_execution=allow_code_execution,
                uploaded_files=uploaded_files,
            )

        with st.expander("Runtime trace", expanded=False):
            st.json(st.session_state.get("debug", {}))

    with dev_tab:
        render_developer_suite()

    with roadmap_tab:
        render_scenario_planner()

    with imports_tab:
        render_imported_codebase()


if __name__ == "__main__":
    main()
