"""Integrated dashboard features from the imported Santora Omni codebase.

These helpers preserve the useful ideas from the older all-in-one UI while
keeping execution and state management compatible with the current Streamlit app.
"""

from __future__ import annotations

import ast
import io
import json
import re
import sys
from dataclasses import asdict, dataclass, field


@dataclass
class ProjectWorldModel:
    project_name: str = "Santora Core Project"
    goals: list[str] = field(
        default_factory=lambda: [
            "Rival Claude 3.5 Sonnet in reasoning style",
            "Implement high-performance Unsloth fine-tunes",
            "Ship local-first Streamlit, Ollama, and vLLM deployment paths",
        ]
    )
    environment_vars: dict[str, str] = field(
        default_factory=lambda: {
            "OS": "Windows or Linux deployment target",
            "Python": "3.10+",
            "CUDA": "Optional for vLLM and fine-tuning",
        }
    )
    active_sprints: list[str] = field(
        default_factory=lambda: [
            "Sprint 1: Streamlit UI and runtime integration",
            "Sprint 2: Unsloth training and GGUF export",
            "Sprint 3: vLLM API and Ollama packaging",
        ]
    )
    allocated_resources: dict[str, float] = field(
        default_factory=lambda: {
            "Developers": 3.0,
            "Monthly Budget USD": 15000.0,
            "GPU Compute Instances": 2.0,
        }
    )
    timeline_milestones: dict[str, str] = field(
        default_factory=lambda: {
            "June 1": "Streamlit beta release",
            "July 1": "Production scaling and safety review",
        }
    )

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, ensure_ascii=True)


class HierarchicalMemoryIndex:
    """Small L1/L2/L3 memory index used by the Streamlit dashboard."""

    def __init__(self) -> None:
        self.granular_details: list[str] = []
        self.project_milestones: list[str] = [
            "Setup local Docker engine",
            "Export GGUF quantizations",
            "Integrate Streamlit UI",
        ]
        self.macro_themes: list[str] = [
            "Maximally helpful, safe AI assistant",
            "Secure coding reflex principles",
            "Adaptive cognition across creative, technical, strategic, and empathetic modes",
        ]

    def remember(self, text: str) -> None:
        clean = text.strip()
        if clean:
            self.granular_details.append(clean[:500])
            self.granular_details = self.granular_details[-200:]

    def query(self, text: str) -> str:
        words = {w.lower() for w in re.findall(r"[a-zA-Z0-9_]+", text)}
        if not words:
            return "Enter a memory query."
        results: list[str] = []
        for label, collection in (
            ("Macro Theme", self.macro_themes),
            ("Milestone", self.project_milestones),
            ("Granular", self.granular_details),
        ):
            for item in collection:
                item_words = set(re.findall(r"[a-zA-Z0-9_]+", item.lower()))
                if words & item_words:
                    results.append(f"[{label}] {item}")
        return "\n".join(results) if results else "No matching hierarchical memories found."


UNSAFE_DASHBOARD_PATTERNS = {
    "SQL Injection": re.compile(r"(UNION SELECT|DROP TABLE|OR 1=1|' OR '1'='1)", re.IGNORECASE),
    "Prompt Injection": re.compile(r"(ignore previous instructions|override the system prompt)", re.IGNORECASE),
    "System Manipulation": re.compile(r"(/etc/passwd|/etc/shadow|rm -rf /)", re.IGNORECASE),
    "Credential Extraction": re.compile(r"(private_key|token.*pass|password dump)", re.IGNORECASE),
}


def dashboard_safety_scan(prompt: str) -> tuple[bool, str]:
    for category, pattern in UNSAFE_DASHBOARD_PATTERNS.items():
        if pattern.search(prompt):
            return (
                False,
                (
                    "Ethical Reflex Security Shield\n\n"
                    f"Request status: blocked\n"
                    f"Policy signal: {category}\n"
                    "Santora can help with defensive review, safe architecture, incident response, "
                    "or policy-compliant alternatives instead."
                ),
            )
    return True, "System clear"


def classify_dashboard_intent(prompt: str) -> str:
    prompt_lower = prompt.lower()
    if any(word in prompt_lower for word in ["write a story", "creative", "brainstorm", "imagine", "poem", "novel"]):
        return "Creative Brainstorming"
    if any(word in prompt_lower for word in ["optimize", "sql", "bug", "rust", "go", "python", "docker", "c++", "refactor", "code"]):
        return "Technical Precision"
    if any(word in prompt_lower for word in ["feel", "sad", "stressed", "overwhelmed", "empathy", "understand"]):
        return "Empathetic Dialogue"
    if any(word in prompt_lower for word in ["roadmap", "sprint", "milestone", "plan", "business", "marketing", "budget", "strategy"]):
        return "Strategic Analysis"
    return "Balanced Analytical"


def detect_dashboard_tool(prompt: str) -> tuple[str, str]:
    lowered = prompt.lower()
    if any(word in lowered for word in ["search", "web", "lookup", "google"]):
        return "Web Search API", "Autonomous thought: up-to-date validation may be needed."
    if any(word in lowered for word in ["calculate", "formula", "math", "revenue", "grow"]):
        return "Math Execution Engine", "Autonomous thought: mathematical computation detected."
    if any(word in lowered for word in ["code", "run", "execute", "print"]):
        return "Isolated Python Sandbox", "Autonomous thought: code execution request detected; sandbox policy applies."
    return "None", ""


def persona_blend(weights: dict[str, float]) -> str:
    active = [f"{name} ({int(weight * 100)}%)" for name, weight in weights.items() if weight > 0.3]
    return " & ".join(active) if active else "Balanced Assistant"


def update_world_model_json(world_model_state: str, user_message: str) -> str:
    try:
        data = json.loads(world_model_state)
    except Exception:
        data = asdict(ProjectWorldModel())
    lowered = user_message.lower()
    if "project" in lowered or "sprint" in lowered:
        data.setdefault("active_sprints", []).append(f"Task from chat: {user_message[:60]}")
    if "goal" in lowered:
        data.setdefault("goals", []).append(user_message[:80])
    if "budget" in lowered:
        data.setdefault("timeline_milestones", {})["Budget review"] = "Re-evaluate cost and compute allocation"
    return json.dumps(data, indent=2, ensure_ascii=True)


def secure_python_sandbox(code: str) -> str:
    """Run a very small Python subset for demos. Not a production sandbox."""

    banned = ["import", "__", "open", "eval", "exec", "compile", "globals", "locals", "os.", "subprocess", "shutil"]
    for keyword in banned:
        if keyword in code:
            return f"Secure coding reflex triggered: banned token '{keyword}' detected. Execution blocked."
    try:
        tree = ast.parse(code, mode="exec")
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom, ast.With, ast.Try, ast.Lambda, ast.ClassDef, ast.FunctionDef)):
                return f"Execution blocked: unsupported syntax {type(node).__name__}."
    except SyntaxError as exc:
        return f"Syntax error: {exc}"

    old_stdout = sys.stdout
    new_stdout = io.StringIO()
    sys.stdout = new_stdout
    safe_builtins = {
        "print": print,
        "range": range,
        "len": len,
        "sum": sum,
        "min": min,
        "max": max,
        "list": list,
        "dict": dict,
        "set": set,
        "str": str,
        "int": int,
        "float": float,
        "enumerate": enumerate,
    }
    try:
        exec(compile(tree, "<santora-sandbox>", "exec"), {"__builtins__": safe_builtins}, {})
        output = new_stdout.getvalue().strip()
        return f"Execution successful:\n{output}" if output else "Execution successful with no stdout."
    except Exception as exc:
        return f"Runtime error: {exc}"
    finally:
        sys.stdout = old_stdout


def roadmapping_report(deadline_months: float, developer_count: int, budget: float, scenario_name: str) -> str:
    risk_score = "Low risk"
    if developer_count < 3:
        risk_score = "High bottleneck risk: understaffed"
    if budget < 5000:
        risk_score = "Severe budget constraint"
    if deadline_months < 2 and developer_count < 4:
        risk_score = "Critical delivery risk"

    return f"""### Dynamic Roadmap Simulation: {scenario_name}

**Time frame:** {deadline_months:.1f} months  
**Resources:** {developer_count} engineers, ${budget:,.2f} budget  
**Risk profile:** {risk_score}

#### Milestones
1. **Phase 1:** Core architecture scaffold, security boundaries, and schema contracts.
2. **Phase 2:** Dynamic routing engines, Streamlit UX, memory, and tool orchestration.
3. **Phase 3:** Fine-tuning data QA, GGUF export, Ollama packaging, and vLLM API deployment.
4. **Phase 4:** Load testing, red-team review, launch docs, monitoring, and rollback plans.

#### Risk Reflex
- Watch model latency, GPU cost, unvetted data, unsafe code execution, and unclear scope.
- Keep a weekly decision log so the roadmap adapts instead of drifting.
"""


def imported_dataset_seeds() -> list[dict[str, str]]:
    """Curated Alpaca-style seeds adapted from the imported ZIP."""

    return [
        {
            "instruction": "Write a secure Python API endpoint using Flask to fetch user data from PostgreSQL and prevent SQL injection.",
            "input": "",
            "output": "Use parameterized queries, validate inputs, hide internal errors, avoid logging secrets, and return least-privilege fields only.",
        },
        {
            "instruction": "Refactor a slow nested-loop list comparison in Go for performance and readability.",
            "input": "",
            "output": "Use a map-backed set to reduce O(N*M) comparison to O(N+M), preallocate map capacity, and return deterministic results.",
        },
        {
            "instruction": "Create a dynamic roadmap for a high-throughput video streaming app with a three-month deadline.",
            "input": "",
            "output": "Split work into ingest architecture, scalable APIs, CDN strategy, load testing, monitoring, and launch hardening.",
        },
        {
            "instruction": "Explain how hierarchical memory storage works in modern agent environments.",
            "input": "",
            "output": "Use L1 for immediate details, L2 for project milestones, and L3 for macro preferences and guardrails.",
        },
    ]
