"""Human admin CLI for approval and execution.

This is deliberately separate from the LangGraph agent. The agent proposes;
a human approves and executes here.
"""
from __future__ import annotations

import argparse
import json

from .approvals import ApprovalStore
from .audit import AuditLogger
from .config import Settings
from .sql.mysql import MySqlAdapter
from .sql.sqlserver import SqlServerAdapter
from .sql.views import ViewService
from .sql.writes import WriteService


def _adapter(settings: Settings, target: str):
    if target == "sqlserver":
        return SqlServerAdapter(settings.sqlserver, settings.query_timeout_seconds)
    if target == "mysql":
        return MySqlAdapter(settings.mysql, settings.query_timeout_seconds)
    raise ValueError(f"Unknown target: {target}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Enterprise Data Agent admin")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    for name in ("show", "approve", "reject", "execute"):
        item = sub.add_parser(name)
        item.add_argument("proposal_id")
        if name != "show":
            item.add_argument("--approver", required=True)
    args = parser.parse_args()

    settings = Settings.from_env()
    store = ApprovalStore(settings.approval_db_path)
    audit = AuditLogger(settings.audit_log_path)

    if args.command == "list":
        print(json.dumps(store.list(), indent=2, default=str))
        return
    if args.command == "show":
        print(json.dumps(store.get(args.proposal_id), indent=2, default=str))
        return
    if args.command == "approve":
        print(json.dumps(store.approve(args.proposal_id, args.approver), indent=2, default=str))
        return
    if args.command == "reject":
        print(json.dumps(store.reject(args.proposal_id, args.approver), indent=2, default=str))
        return

    proposal = store.get(args.proposal_id)
    adapter = _adapter(settings, proposal["target"])
    if proposal["kind"] == "create_view":
        service = ViewService(adapter, store, audit, allow_ddl=settings.allow_ddl)
        result = service.execute_approved(args.proposal_id, approver=args.approver)
    elif proposal["kind"] == "write":
        service = WriteService(
            adapter, store, audit,
            allow_writes=settings.allow_writes,
            max_affected_rows=settings.max_affected_rows,
        )
        result = service.execute_approved(args.proposal_id, approver=args.approver)
    else:
        raise ValueError(f"Unknown proposal kind: {proposal['kind']}")
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
