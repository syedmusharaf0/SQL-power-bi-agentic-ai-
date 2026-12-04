"""Clean view-creation workflow.

Agent proposes a view from one validated SELECT. The system previews sample
rows, captures the previous definition for rollback, and waits for human
approval. Admin execution creates/replaces the view and audits it.
"""
from __future__ import annotations

from typing import Any

from ..approvals import ApprovalStore
from ..audit import AuditLogger
from .base import BaseSqlAdapter
from .guard import validate_readonly_sql, validate_view_name


class ViewService:
    def __init__(self, adapter: BaseSqlAdapter, approvals: ApprovalStore,
                 audit: AuditLogger, *, allow_ddl: bool) -> None:
        self.adapter = adapter
        self.approvals = approvals
        self.audit = audit
        self.allow_ddl = allow_ddl

    def propose(self, view_name: str, select_sql: str, *, description: str = "",
                requested_by: str = "agent") -> dict[str, Any]:
        schema, view = validate_view_name(view_name, self.adapter.default_schema or "dbo")
        cleaned_select = validate_readonly_sql(select_sql)
        qualified = f"{schema}.{view}" if self.adapter.dialect == "sqlserver" else view
        ddl = self.adapter.create_or_replace_view_sql(qualified, cleaned_select)
        previous_definition = None
        try:
            previous_definition = self.adapter.get_view_definition(qualified)
        except Exception:
            previous_definition = None
        preview_rows = self.adapter.run_readonly_query(cleaned_select, limit=20)
        # No DROP rollback: this agent must not delete anything. When a view
        # already exists, keep its previous definition for manual restore.
        rollback_sql = previous_definition or ""
        proposal = self.approvals.create(
            kind="create_view",
            target=self.adapter.dialect,
            payload={
                "view_name": qualified,
                "select_sql": cleaned_select,
                "ddl": ddl,
                "description": description,
                "previous_definition": previous_definition,
                "rollback_sql": rollback_sql,
            },
            preview={
                "view_name": qualified,
                "ddl": ddl,
                "sample_rows": preview_rows,
                "replaces_existing": bool(previous_definition),
            },
            requested_by=requested_by,
        )
        self.audit.log("view_proposed", proposal_id=proposal["id"],
                       target=self.adapter.dialect, view_name=qualified)
        return proposal

    def execute_approved(self, proposal_id: str, *, approver: str) -> dict[str, Any]:
        if not self.allow_ddl:
            raise PermissionError("ALLOW_DDL=false; view creation is disabled")
        proposal = self.approvals.get(proposal_id)
        if proposal["kind"] != "create_view" or proposal["target"] != self.adapter.dialect:
            raise ValueError("Proposal does not belong to this SQL module")
        if proposal["status"] != "approved":
            raise PermissionError("Proposal is not approved")
        payload = proposal["payload"]
        # Rebuild DDL from validated parts instead of trusting stored text blindly.
        ddl = self.adapter.create_or_replace_view_sql(payload["view_name"], payload["select_sql"])
        try:
            self.adapter.execute_ddl(ddl)
        except Exception as exc:
            self.approvals.mark_failed(proposal_id)
            self.audit.log("view_failed", proposal_id=proposal_id, approver=approver, error=str(exc))
            raise
        self.approvals.mark_executed(proposal_id)
        self.audit.log("view_executed", proposal_id=proposal_id, approver=approver,
                       view_name=payload["view_name"])
        return {"proposal_id": proposal_id, "view_name": payload["view_name"], "status": "executed"}
