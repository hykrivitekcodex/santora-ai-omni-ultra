"""Autonomous tool orchestration with safe defaults."""

from __future__ import annotations

import ast
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from .config import AppConfig
from .safety import scan_code_security
from .types import ToolResult


MATH_ALLOWED_NAMES = {name: getattr(math, name) for name in dir(math) if not name.startswith("_")}
MATH_ALLOWED_NAMES.update({"abs": abs, "round": round, "min": min, "max": max, "sum": sum, "pow": pow})


def extract_code_block(text: str, language: str = "python") -> str | None:
    pattern = re.compile(rf"```(?:{language}|py)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
    match = pattern.search(text)
    if match:
        return match.group(1).strip()
    return None


def math_solver(message: str) -> ToolResult:
    """Safely evaluate simple math expressions."""

    expr_match = re.search(r"(?i)(?:calculate|compute|solve|=)\s*([\d\s\.\+\-\*\/\%\(\),a-z_]+)", message)
    expression = expr_match.group(1).strip() if expr_match else message.strip()
    try:
        tree = ast.parse(expression, mode="eval")
        for node in ast.walk(tree):
            if isinstance(node, (ast.Call, ast.Name, ast.Load, ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Tuple)):
                continue
            if isinstance(node, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.FloorDiv, ast.USub, ast.UAdd)):
                continue
            raise ValueError(f"Unsupported math syntax: {type(node).__name__}")
        result = eval(compile(tree, "<math>", "eval"), {"__builtins__": {}}, MATH_ALLOWED_NAMES)
        return ToolResult("math_solver", f"{expression} = {result}")
    except Exception as exc:
        return ToolResult("math_solver", f"Math tool skipped: {exc}", ok=False)


def code_simulator(message: str, config: AppConfig, allow_execution: bool = False) -> ToolResult:
    """Analyze or execute a Python snippet with timeout when explicitly enabled."""

    code = extract_code_block(message) or message
    findings = scan_code_security(code)
    if findings:
        return ToolResult(
            "code_simulator",
            "Security findings before execution: " + ", ".join(findings),
            ok=False,
            metadata={"findings": findings},
        )
    if not allow_execution:
        return ToolResult(
            "code_simulator",
            "Code execution is disabled. Virtual scan found no obvious high-risk pattern.",
            metadata={"executed": False},
        )
    with tempfile.TemporaryDirectory(prefix="santora_exec_") as tmp:
        script = Path(tmp) / "snippet.py"
        script.write_text(code, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(script)],
                cwd=tmp,
                text=True,
                capture_output=True,
                timeout=config.max_tool_seconds,
                env={"PYTHONIOENCODING": "utf-8"},
                shell=False,
            )
            output = (proc.stdout + "\n" + proc.stderr).strip()
            return ToolResult(
                "code_simulator",
                output[:4000] or f"Process exited with code {proc.returncode}.",
                ok=proc.returncode == 0,
                metadata={"returncode": proc.returncode, "executed": True},
            )
        except subprocess.TimeoutExpired:
            return ToolResult("code_simulator", "Execution timed out.", ok=False, metadata={"executed": True})


def secure_code_review(message: str) -> ToolResult:
    code = extract_code_block(message) or message
    findings = scan_code_security(code)
    if not findings:
        return ToolResult("secure_code_review", "No obvious SQL injection, shell injection, unsafe deserialization, or hardcoded secret pattern detected.")
    advice = {
        "sql_injection": "Use parameterized queries or ORM bind parameters.",
        "shell_injection": "Avoid shell=True; pass argument arrays and validate inputs.",
        "unsafe_deserialization": "Avoid pickle/yaml.load for untrusted data; use safe_load or signed formats.",
        "hardcoded_secret": "Move secrets to environment variables or a secret manager and rotate exposed values.",
    }
    lines = [f"- {finding}: {advice.get(finding, 'Review and harden this pattern.')}" for finding in findings]
    return ToolResult("secure_code_review", "\n".join(lines), ok=False, metadata={"findings": findings})


def roadmap_builder(message: str) -> ToolResult:
    roadmap = {
        "now": ["Define success metric", "Build minimal runnable path", "Validate security and data boundaries"],
        "next": ["Add tests", "Package deployment", "Collect feedback from real prompts"],
        "later": ["Fine-tune on curated data", "Benchmark quality", "Scale API and monitoring"],
        "risks": ["Model availability", "GPU cost", "unsafe tool execution", "overclaiming model capability"],
    }
    return ToolResult("roadmap_builder", json.dumps(roadmap, indent=2), metadata={"roadmap": roadmap})


def asset_generator(message: str, config: AppConfig) -> ToolResult:
    """Create a simple OBJ concept artifact for 3D ideation prompts."""

    config.generated_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", message.lower()).strip("-")[:40] or "concept"
    path = config.generated_dir / f"{slug}-concept.obj"
    vertices = [
        (-1.8, 0.0, -0.7),
        (1.8, 0.0, -0.7),
        (1.6, 0.0, 0.7),
        (-1.6, 0.0, 0.7),
        (-1.2, 0.65, -0.45),
        (0.8, 0.75, -0.45),
        (1.0, 0.65, 0.45),
        (-1.0, 0.65, 0.45),
    ]
    faces = [(1, 2, 3, 4), (5, 8, 7, 6), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 8, 4), (4, 8, 5, 1)]
    lines = ["# Santora Omni generated concept mesh", f"# Prompt: {message[:200]}"]
    lines += [f"v {x:.3f} {y:.3f} {z:.3f}" for x, y, z in vertices]
    lines += ["f " + " ".join(str(i) for i in face) for face in faces]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ToolResult(
        "asset_generator",
        f"Generated starter OBJ concept: {path}. Pair it with a model-generated design brief or marketing pitch.",
        metadata={"path": str(path)},
    )


def orchestrate_tools(
    tool_names: list[str],
    message: str,
    config: AppConfig,
    allow_code_execution: bool = False,
) -> list[ToolResult]:
    """Run selected tools in a deterministic, auditable order."""

    results: list[ToolResult] = []
    for tool_name in tool_names:
        if tool_name == "math_solver":
            results.append(math_solver(message))
        elif tool_name == "code_simulator":
            results.append(code_simulator(message, config, allow_execution=allow_code_execution))
        elif tool_name == "secure_code_review":
            results.append(secure_code_review(message))
        elif tool_name == "roadmap_builder":
            results.append(roadmap_builder(message))
        elif tool_name == "asset_generator":
            results.append(asset_generator(message, config))
    return results
