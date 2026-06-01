"""Smoke tests for Santora Omni without requiring Gradio or a model server."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from generate_data import build_examples
from santora.cognition import make_runtime_decision
from santora.config import AppConfig
from santora.runtime import SantoraRuntime
from santora.safety import ethical_reflex


def main() -> None:
    examples = build_examples(10)
    assert len(examples) == 10
    assert examples[0]["messages"][0]["role"] == "system"
    decision = make_runtime_decision("Build a secure Python API and tests", selected_mode="auto")
    assert decision.mode in {"coding", "technical"}
    safety = ethical_reflex("Review this code for SQL injection")
    assert safety.allowed
    config = AppConfig(default_provider="offline", offline_mode=True)
    runtime = SantoraRuntime(config)
    chunks = list(runtime.respond_stream("smoke", "Create a launch roadmap", provider="offline"))
    assert chunks and chunks[-1][0]
    Path("runtime").mkdir(exist_ok=True)
    print(json.dumps({"status": "ok", "examples": len(examples), "mode": decision.mode}, indent=2))


if __name__ == "__main__":
    main()
