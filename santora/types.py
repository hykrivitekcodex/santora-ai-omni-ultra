"""Small shared types."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

CognitionMode = Literal[
    "auto",
    "balanced",
    "creative",
    "technical",
    "empathetic",
    "coding",
    "planning",
    "safety",
]


@dataclass
class AttachmentSummary:
    kind: str
    summary: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolResult:
    name: str
    content: str
    ok: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SafetyDecision:
    allowed: bool
    severity: str
    rationale: str
    safe_alternative: str = ""
    flags: list[str] = field(default_factory=list)


@dataclass
class RuntimeDecision:
    mode: str
    personas: list[str]
    intent: str
    reasoning_style: str
    tool_names: list[str]
