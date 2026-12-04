"""Controlled write proposals and approved execution."""
from __future__ import annotations

from typing import Any

from ..approvals import ApprovalStore
from ..audit import AuditLogger
from .base import BaseSqlAdapter
from .guard import validate_readonly_sql, validate_write_sql


class WriteService:
    def __init__(self, adapter: BaseSqlAdapter, approvals: ApprovalStore,
                 audit: AuditLogger, *, allow_writes: bool, max_affected_rows: int) -> None:
        self.adapter = adapter
        self.approvals = approvals
        self.audit = audit
        self.allow_writes = allow_writes
        self.max_affected_rows = max_affected_rows

    def propose(self, sql: str, *, requested_by: str = "agent",
                preview_select: str | None = None) -> dict[str, Any]:
        cleaned = validate_write_sql(sql)
        preview: dict[str, Any] = {"sql": cleaned, "dialect": self.adapter.dialect}
        if preview_select:
            preview["preview_rows"] = self.adapter.run_readonly_query(
                validate_readonly_sql(preview_select), limit=20
            )
        proposal = self.approvals.create(
            kind="write",
            target=self.adapter.dialect,
            payload={"sql": cleaned},
            preview=preview,
            requested_by=requested_by,
        )
        self.audit.log("write_proposed", proposal_id=proposal["id"], target=self.adapter.dialect)
        return proposal

    def execute_approved(self, proposal_id: str, *, approver: str) -> dict[str, Any]:
        if not self.allow_writes:
            raise PermissionError("ALLOW_WRITES=false; write execution is disabled")
        proposal = self.approvals.get(proposal_id)
        if proposal["kind"] != "write" or proposal["target"] != self.adapter.dialect:
            raise ValueError("Proposal does not belong to this SQL module")
        if proposal["status"] != "approved":
            raise PermissionError("Proposal is not approved")
        try:
            affected = self.adapter.execute_write(
                validate_write_sql(proposal["payload"]["sql"]),
                max_affected_rows=self.max_affected_rows,
            )
        except Exception as exc:
            self.approvals.mark_failed(proposal_id)
            self.audit.log("write_failed", proposal_id=proposal_id, approver=approver, error=str(exc))
            raise
        self.approvals.mark_executed(proposal_id)
        self.audit.log("write_executed", proposal_id=proposal_id, approver=approver, affected_rows=affected)
        return {"proposal_id": proposal_id, "affected_rows": affected, "status": "executed"}
