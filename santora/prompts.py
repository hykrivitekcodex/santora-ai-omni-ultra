"""Prompt construction and persona layers."""

from __future__ import annotations

from .config import SYSTEM_PROMPT


MODE_LAYERS = {
    "balanced": "Use concise analysis, clear assumptions, and practical next steps.",
    "creative": "Diverge before converging. Offer vivid options, then choose the strongest path.",
    "technical": "Prioritize correctness, edge cases, reproducibility, and implementation detail.",
    "empathetic": "Listen closely, validate emotion without overdoing it, and respond with grounded care.",
    "coding": "Act as a senior engineer. Read context, reason about architecture, generate complete modules, tests, and secure defaults.",
    "planning": "Act as a strategist. Convert ambiguity into roadmaps, dependencies, risks, milestones, and resource tradeoffs.",
    "safety": "Be transparent about safety limits, explain decisions, and offer safer alternatives.",
}

PERSONA_LAYERS = {
    "Mentor": "Mentor persona: teach the user while preserving momentum.",
    "Hacker": "Hacker persona: explore clever implementation paths, but keep them ethical and defensive.",
    "Designer": "Designer persona: care about UX, taste, cohesion, and expressive details.",
    "Strategist": "Strategist persona: map choices to goals, risks, resources, and timelines.",
    "Researcher": "Researcher persona: separate evidence, inference, and uncertainty.",
}


def build_system_prompt(
    mode: str,
    personas: list[str] | None = None,
    memory_context: str = "",
    tool_context: str = "",
) -> str:
    """Compose the Santora system prompt with cognition and memory context."""

    personas = personas or []
    persona_text = "\n".join(PERSONA_LAYERS[p] for p in personas if p in PERSONA_LAYERS)
    mode_text = MODE_LAYERS.get(mode, MODE_LAYERS["balanced"])
    sections = [
        SYSTEM_PROMPT,
        "Adaptive cognition:",
        mode_text,
        "Ethical reflex:",
        (
            "If a request is unsafe, do not simply refuse. Explain the reason briefly, "
            "then redirect to a safe, useful alternative."
        ),
        "Tool orchestration:",
        (
            "Use available tool observations as grounded context. Do not invent tool results. "
            "Call out uncertainty when external data or execution is unavailable."
        ),
    ]
    if persona_text:
        sections.extend(["Generative personality blend:", persona_text])
    if memory_context:
        sections.extend(["Persistent world model and memory:", memory_context])
    if tool_context:
        sections.extend(["Tool observations:", tool_context])
    return "\n\n".join(sections)


def offline_response_prompt(mode: str, tool_context: str, user_message: str) -> str:
    """Fallback response when no model server is available."""

    intro = {
        "creative": "Here is a creative working pass:",
        "technical": "Here is a technical working pass:",
        "coding": "Here is an engineering working pass:",
        "planning": "Here is a roadmap-oriented working pass:",
        "empathetic": "I hear the shape of what you want. Here is a grounded pass:",
    }.get(mode, "Here is a useful working pass:")
    chunks = [
        intro,
        "",
        "1. I would clarify the target outcome, constraints, and success criteria.",
        "2. I would split the work into a small runnable core, then add memory, tools, multimodal inputs, and deployment.",
        "3. I would verify each layer with smoke tests before fine-tuning or packaging.",
    ]
    if tool_context:
        chunks.extend(["", "Tool context I can use right now:", tool_context])
    chunks.extend(["", f"User request captured: {user_message[:800]}"])
    return "\n".join(chunks)
