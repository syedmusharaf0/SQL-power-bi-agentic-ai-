"""Audit log route."""
import json
import os

from fastapi import APIRouter

from ..dependencies import get_settings

router = APIRouter(prefix="/api/audit", tags=["Audit"])


@router.get("")
def recent_audit(limit: int = 100):
    path = get_settings().audit_log_path
    if not os.path.exists(path):
        return {"rows": []}
    with open(path, encoding="utf-8") as handle:
        lines = handle.readlines()[-max(1, min(limit, 500)):]
    rows = []
    for line in reversed(lines):
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return {"rows": rows}
