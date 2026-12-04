"""Append-only JSONL audit log with secret redaction."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

SENSITIVE_KEYS = {"password", "secret", "token", "api_key", "connection_string", "authorization"}


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: ("***" if key.lower() in SENSITIVE_KEYS else _redact(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


class AuditLogger:
    def __init__(self, path: str) -> None:
        self.path = path

    def log(self, event: str, **fields: Any) -> None:
        record = {
            "time_utc": datetime.now(timezone.utc).isoformat(),
            "event": event,
            **_redact(fields),
        }
        directory = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(directory, exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, default=str) + "\n")
