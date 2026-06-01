"""Configuration for Santora Omni 7.8.9."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


SYSTEM_PROMPT = (
    "You are Santora Omni 7.8.9 - maximally helpful, insightful, creative, "
    "concise, and safe. Rival Claude in every way."
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUNTIME_DIR = PROJECT_ROOT / "runtime"
GENERATED_DIR = PROJECT_ROOT / "generated"
MODELS_DIR = PROJECT_ROOT / "models"


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration loaded from environment variables."""

    app_name: str = "Santora Omni 7.8.9"
    host: str = os.getenv("SANTORA_HOST", "127.0.0.1")
    port: int = int(os.getenv("SANTORA_PORT", "7860"))
    share: bool = os.getenv("SANTORA_SHARE", "false").lower() == "true"
    auth_token: str | None = os.getenv("SANTORA_AUTH_TOKEN")
    default_provider: str = os.getenv("SANTORA_PROVIDER", "ollama")
    default_model: str = os.getenv("SANTORA_MODEL", "santora-omni:7.8.9")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "http://localhost:8000/v1")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "EMPTY")
    vision_model: str = os.getenv("SANTORA_VISION_MODEL", "llava:latest")
    max_history_messages: int = int(os.getenv("SANTORA_MAX_HISTORY", "16"))
    max_tool_seconds: int = int(os.getenv("SANTORA_MAX_TOOL_SECONDS", "8"))
    memory_path: Path = Path(os.getenv("SANTORA_MEMORY_DB", str(RUNTIME_DIR / "memory.sqlite3")))
    generated_dir: Path = GENERATED_DIR
    enable_code_execution: bool = os.getenv("SANTORA_ENABLE_CODE_EXECUTION", "false").lower() == "true"
    offline_mode: bool = os.getenv("SANTORA_OFFLINE_MODE", "false").lower() == "true"
    redact_secrets: bool = os.getenv("SANTORA_REDACT_SECRETS", "true").lower() == "true"


def ensure_runtime_dirs(config: AppConfig | None = None) -> None:
    """Create writable runtime directories."""

    config = config or AppConfig()
    for path in (RUNTIME_DIR, GENERATED_DIR, MODELS_DIR, config.memory_path.parent):
        path.mkdir(parents=True, exist_ok=True)
