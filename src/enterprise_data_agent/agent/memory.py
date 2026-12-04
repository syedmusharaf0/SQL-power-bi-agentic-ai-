"""Persistent conversation memory for the data agents.

Memory is scoped by module and session, so the SQL Server, MySQL and
Power BI agents remember their own previous questions and answers without
mixing contexts. Messages are stored locally in SQLite for development;
production deployments should move this store behind authenticated user
identity and a managed database.
"""
from __future__ import annotations

import os
import re
import sqlite3
from datetime import datetime, timezone

_SECRET_ASSIGNMENT = re.compile(
    r"(?i)\b(api[_-]?key|password|passwd|secret|token|client[_-]?secret)\b"
    r"(\s*[:=]\s*)(\S+)"
)
_BEARER_TOKEN = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+")
_GROQ_KEY = re.compile(r"\bgsk_[A-Za-z0-9_-]+\b")
MAX_STORED_CHARS = 20_000


def redact_secrets(text: str) -> str:
    """Remove obvious secret values before a message is stored."""
    cleaned = _SECRET_ASSIGNMENT.sub(r"\1\2[REDACTED]", text or "")
    cleaned = _BEARER_TOKEN.sub("Bearer [REDACTED]", cleaned)
    return _GROQ_KEY.sub("[REDACTED]", cleaned)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ConversationMemoryStore:
    """SQLite-backed, append-only conversation memory."""

    def __init__(self, path: str) -> None:
        self.path = path
        directory = os.path.dirname(os.path.abspath(path))
        os.makedirs(directory, exist_ok=True)
        with self._connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    module TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_conversation_messages_scope
                ON conversation_messages (module, session_id, id)
                """
            )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def history(
        self, *, session_id: str, module: str, limit: int = 40
    ) -> list[tuple[str, str]]:
        """Return the newest messages in chronological order.

        A positive limit is raised to at least 20 messages, so the agent
        always receives at least the previous 10 user/assistant turns.
        """
        safe_limit = max(20, min(int(limit), 100)) if int(limit) > 0 else 0
        if safe_limit == 0:
            return []
        with self._connect() as db:
            rows = db.execute(
                """
                SELECT role, content
                FROM conversation_messages
                WHERE session_id = ? AND module = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, module, safe_limit),
            ).fetchall()
        return [(row["role"], row["content"]) for row in reversed(rows)]

    def append(
        self, *, session_id: str, module: str, role: str, content: str
    ) -> None:
        if role not in {"user", "assistant"}:
            raise ValueError(f"Unsupported memory role: {role}")
        cleaned = redact_secrets(content).strip()[:MAX_STORED_CHARS]
        if not cleaned:
            return
        with self._connect() as db:
            db.execute(
                """
                INSERT INTO conversation_messages
                    (session_id, module, role, content, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session_id, module, role, cleaned, _now()),
            )

    def append_turn(
        self, *, session_id: str, module: str, question: str, answer: str
    ) -> None:
        """Store one completed user/assistant turn."""
        self.append(session_id=session_id, module=module, role="user", content=question)
        self.append(
            session_id=session_id, module=module, role="assistant", content=answer
        )
