"""Adaptive cognition and persona routing."""

from __future__ import annotations

import re

from .types import RuntimeDecision


KEYWORDS = {
    "coding": {
        "code",
        "bug",
        "repo",
        "refactor",
        "test",
        "api",
        "docker",
        "python",
        "rust",
        "go",
        "c++",
        "sql",
        "stacktrace",
        "compile",
    },
    "planning": {
        "roadmap",
        "timeline",
        "milestone",
        "budget",
        "resource",
        "risk",
        "priority",
        "deadline",
        "what-if",
        "scenario",
    },
    "creative": {
        "story",
        "brand",
        "pitch",
        "idea",
        "brainstorm",
        "design",
        "remix",
        "campaign",
        "worldbuild",
    },
    "empathetic": {
        "feel",
        "stressed",
        "worried",
        "sad",
        "angry",
        "relationship",
        "overwhelmed",
        "anxious",
    },
    "technical": {
        "derive",
        "prove",
        "architecture",
        "latency",
        "throughput",
        "security",
        "vulnerability",
        "math",
        "optimize",
    },
}


TOOL_KEYWORDS = {
    "math_solver": {"calculate", "compute", "equation", "derive", "math", "proof"},
    "code_simulator": {"simulate", "run code", "execute", "stacktrace", "debug"},
    "secure_code_review": {"security", "vulnerability", "sql injection", "xss", "secret", "token"},
    "roadmap_builder": {"roadmap", "timeline", "milestone", "risk", "deadline"},
    "asset_generator": {"3d", "obj", "model", "sketch", "car mod", "prototype"},
}


def _score(text: str, words: set[str]) -> int:
    lowered = text.lower()
    return sum(1 for word in words if word in lowered)


def detect_mode(message: str, selected_mode: str = "auto") -> str:
    """Pick a cognition mode from the user message unless explicitly selected."""

    if selected_mode and selected_mode != "auto":
        return selected_mode
    scores = {mode: _score(message, words) for mode, words in KEYWORDS.items()}
    best, points = max(scores.items(), key=lambda item: item[1])
    if points == 0:
        return "balanced"
    return best


def suggest_personas(mode: str, selected_personas: list[str] | None = None) -> list[str]:
    """Blend persona layers from explicit UI selection and inferred task mode."""

    personas = list(selected_personas or [])
    inferred = {
        "coding": "Hacker",
        "technical": "Researcher",
        "creative": "Designer",
        "planning": "Strategist",
        "empathetic": "Mentor",
        "safety": "Mentor",
    }.get(mode)
    if inferred and inferred not in personas:
        personas.append(inferred)
    return personas[:3]


def detect_tools(message: str, has_image: bool = False, has_audio: bool = False, has_files: bool = False) -> list[str]:
    """Choose candidate tools from request and attachments."""

    lowered = message.lower()
    tools: list[str] = []
    for tool_name, words in TOOL_KEYWORDS.items():
        if any(word in lowered for word in words):
            tools.append(tool_name)
    if has_image:
        tools.append("vision_inspector")
    if has_audio:
        tools.append("audio_transcriber")
    if has_files:
        tools.append("project_file_summarizer")
    return list(dict.fromkeys(tools))


def infer_intent(message: str) -> str:
    """Produce a short intent label for logs and memory."""

    cleaned = re.sub(r"\s+", " ", message.strip())
    if not cleaned:
        return "empty"
    mode = detect_mode(cleaned)
    return f"{mode}:{cleaned[:80]}"


def reasoning_style_for_mode(mode: str) -> str:
    styles = {
        "coding": "implementation-first with tests and security checks",
        "technical": "precise, evidence-aware, edge-case-oriented",
        "creative": "divergent ideation followed by selection",
        "planning": "goal hierarchy, scenarios, risks, and milestones",
        "empathetic": "warm, reflective, and practical",
        "safety": "transparent guardrail with safe alternatives",
    }
    return styles.get(mode, "balanced and concise")


def make_runtime_decision(
    message: str,
    selected_mode: str = "auto",
    selected_personas: list[str] | None = None,
    has_image: bool = False,
    has_audio: bool = False,
    has_files: bool = False,
) -> RuntimeDecision:
    mode = detect_mode(message, selected_mode)
    personas = suggest_personas(mode, selected_personas)
    return RuntimeDecision(
        mode=mode,
        personas=personas,
        intent=infer_intent(message),
        reasoning_style=reasoning_style_for_mode(mode),
        tool_names=detect_tools(message, has_image=has_image, has_audio=has_audio, has_files=has_files),
    )
