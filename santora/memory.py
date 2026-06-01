"""Persistent hierarchical memory and project world model."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Iterator

from .safety import redact_secrets


SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    scope TEXT NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    confidence REAL DEFAULT 0.6,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, scope, key)
);
CREATE TABLE IF NOT EXISTS world_models (
    session_id TEXT PRIMARY KEY,
    json_state TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


class MemoryStore:
    """SQLite-backed memory with granular and macro scopes."""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def add_message(self, session_id: str, role: str, content: str) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO messages(session_id, role, content) VALUES (?, ?, ?)",
                (session_id, role, redact_secrets(content)),
            )

    def get_history(self, session_id: str, limit: int = 16) -> list[dict[str, str]]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def upsert_memory(self, session_id: str, scope: str, key: str, value: str, confidence: float = 0.6) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO memories(session_id, scope, key, value, confidence)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id, scope, key)
                DO UPDATE SET value = excluded.value, confidence = excluded.confidence, updated_at = CURRENT_TIMESTAMP
                """,
                (session_id, scope, key, redact_secrets(value), confidence),
            )

    def get_memory_context(self, session_id: str, limit: int = 12) -> str:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT scope, key, value, confidence FROM memories
                WHERE session_id = ?
                ORDER BY confidence DESC, updated_at DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        if not rows:
            return ""
        return "\n".join(
            f"- {row['scope']}::{row['key']} ({row['confidence']:.2f}): {row['value']}"
            for row in rows
        )

    def get_world_model(self, session_id: str) -> dict:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT json_state FROM world_models WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if not row:
            return {
                "projects": [],
                "active_goals": [],
                "risks": [],
                "style_preferences": [],
                "recent_artifacts": [],
            }
        return json.loads(row["json_state"])

    def save_world_model(self, session_id: str, state: dict) -> None:
        payload = json.dumps(state, ensure_ascii=True, sort_keys=True)
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO world_models(session_id, json_state)
                VALUES (?, ?)
                ON CONFLICT(session_id)
                DO UPDATE SET json_state = excluded.json_state, updated_at = CURRENT_TIMESTAMP
                """,
                (session_id, payload),
            )

    def update_world_model_from_turn(self, session_id: str, intent: str, user_message: str, assistant_text: str) -> dict:
        state = self.get_world_model(session_id)
        lowered = user_message.lower()
        if any(word in lowered for word in ("build", "create", "app", "project", "repo")):
            project_name = "Santora working project" if "santora" in lowered else "User project"
            if project_name not in state["projects"]:
                state["projects"].append(project_name)
        if any(word in lowered for word in ("roadmap", "deadline", "milestone", "goal")):
            goal = intent[:120]
            if goal not in state["active_goals"]:
                state["active_goals"].append(goal)
        if any(word in lowered for word in ("risk", "unsafe", "security", "vulnerability")):
            risk = intent[:120]
            if risk not in state["risks"]:
                state["risks"].append(risk)
        artifact_marker = "generated/"
        if artifact_marker in assistant_text:
            state["recent_artifacts"] = state["recent_artifacts"][-9:] + [assistant_text[:160]]
        self.save_world_model(session_id, state)
        self.upsert_memory(session_id, "recent_intent", intent[:64], user_message[:500], 0.55)
        return state

    def export_debug_state(self, session_id: str) -> dict:
        return {
            "memory_context": self.get_memory_context(session_id),
            "world_model": self.get_world_model(session_id),
        }
