"""Shared API dependencies.

Module adapters stay separate. This file only constructs them from settings.
"""
from __future__ import annotations

from functools import lru_cache

from ..approvals import ApprovalStore
from ..audit import AuditLogger
from ..config import Settings
from ..powerbi.client import PowerBiClient
from ..sql.mysql import MySqlAdapter
from ..sql.sqlserver import SqlServerAdapter
from ..sql.views import ViewService
from ..sql.writes import WriteService


@lru_cache
def get_settings() -> Settings:
    return Settings.from_env()


def get_approvals() -> ApprovalStore:
    return ApprovalStore(get_settings().approval_db_path)


def get_audit() -> AuditLogger:
    return AuditLogger(get_settings().audit_log_path)


def get_sql_adapter(module: str):
    settings = get_settings()
    if module == "sqlserver":
        return SqlServerAdapter(settings.sqlserver, settings.query_timeout_seconds)
    if module == "mysql":
        return MySqlAdapter(settings.mysql, settings.query_timeout_seconds)
    raise ValueError(f"Unknown SQL module: {module}")


def get_write_service(module: str) -> WriteService:
    settings = get_settings()
    return WriteService(
        get_sql_adapter(module), get_approvals(), get_audit(),
        allow_writes=settings.allow_writes,
        max_affected_rows=settings.max_affected_rows,
    )


def get_view_service(module: str) -> ViewService:
    settings = get_settings()
    return ViewService(
        get_sql_adapter(module), get_approvals(), get_audit(),
        allow_ddl=settings.allow_ddl,
    )


def get_powerbi_client() -> PowerBiClient:
    settings = get_settings()
    return PowerBiClient(settings.powerbi, settings.query_timeout_seconds)
