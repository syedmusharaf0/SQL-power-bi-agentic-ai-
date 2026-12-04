"""Human approval store.

The agent creates proposals. A human approves or rejects them through the
admin CLI. Execution checks the stored status again, so a prompt cannot
approve its own write.
"""
from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ApprovalStore:
    def __init__(self, path: str) -> None:
        self.path = path
        directory = os.path.dirname(os.path.abspath(path))
        os.makedirs(directory, exist_ok=True)
        with self._connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS proposals (
                    id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    target TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    preview_json TEXT NOT NULL,
                    requested_by TEXT NOT NULL,
                    status TEXT NOT NULL,
                    approver TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def create(self, *, kind: str, target: str, payload: dict[str, Any],
               preview: dict[str, Any], requested_by: str) -> dict[str, Any]:
        proposal_id = uuid.uuid4().hex[:12]
        now = _now()
        with self._connect() as db:
            db.execute(
                "INSERT INTO proposals VALUES (?, ?, ?, ?, ?, ?, 'pending', NULL, ?, ?)",
                (proposal_id, kind, target, json.dumps(payload), json.dumps(preview, default=str),
                 requested_by, now, now),
            )
        return self.get(proposal_id)

    def get(self, proposal_id: str) -> dict[str, Any]:
        with self._connect() as db:
            row = db.execute("SELECT * FROM proposals WHERE id = ?", (proposal_id,)).fetchone()
        if row is None:
            raise KeyError(f"Proposal not found: {proposal_id}")
        data = dict(row)
        data["payload"] = json.loads(data.pop("payload_json"))
        data["preview"] = json.loads(data.pop("preview_json"))
        return data

    def list(self, status: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT id FROM proposals"
        params: tuple[str, ...] = ()
        if status:
            query += " WHERE status = ?"
            params = (status,)
        query += " ORDER BY created_at DESC"
        with self._connect() as db:
            ids = [row[0] for row in db.execute(query, params).fetchall()]
        return [self.get(proposal_id) for proposal_id in ids]

    def _set_status(self, proposal_id: str, status: str, approver: str | None) -> dict[str, Any]:
        current = self.get(proposal_id)
        allowed = {
            "approved": {"pending"},
            "rejected": {"pending"},
            "executed": {"approved"},
            "failed": {"approved"},
        }
        if current["status"] not in allowed.get(status, set()):
            raise ValueError(f"Cannot move proposal from {current['status']} to {status}")
        with self._connect() as db:
            db.execute(
                "UPDATE proposals SET status = ?, approver = COALESCE(?, approver), updated_at = ? WHERE id = ?",
                (status, approver, _now(), proposal_id),
            )
        return self.get(proposal_id)

    def approve(self, proposal_id: str, approver: str) -> dict[str, Any]:
        return self._set_status(proposal_id, "approved", approver)

    def reject(self, proposal_id: str, approver: str) -> dict[str, Any]:
        return self._set_status(proposal_id, "rejected", approver)

    def mark_executed(self, proposal_id: str) -> dict[str, Any]:
        return self._set_status(proposal_id, "executed", None)

    def mark_failed(self, proposal_id: str) -> dict[str, Any]:
        return self._set_status(proposal_id, "failed", None)
