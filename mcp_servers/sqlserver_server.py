"""SQL Server MCP server. Separate process, separate credentials."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mcp.server.fastmcp import FastMCP

from enterprise_data_agent.approvals import ApprovalStore
from enterprise_data_agent.audit import AuditLogger
from enterprise_data_agent.config import Settings
from enterprise_data_agent.sql.sqlserver import SqlServerAdapter
from enterprise_data_agent.sql.views import ViewService
from enterprise_data_agent.sql.writes import WriteService

settings = Settings.from_env()
adapter = SqlServerAdapter(settings.sqlserver, settings.query_timeout_seconds)
approvals = ApprovalStore(settings.approval_db_path)
audit = AuditLogger(settings.audit_log_path)
writes = WriteService(adapter, approvals, audit, allow_writes=settings.allow_writes,
                      max_affected_rows=settings.max_affected_rows)
views = ViewService(adapter, approvals, audit, allow_ddl=settings.allow_ddl)
mcp = FastMCP("sqlserver")


@mcp.tool()
def sqlserver_search_schema(keyword: str):
    """Search SQL Server tables, views and columns by keyword."""
    return adapter.search_schema(keyword, limit=settings.max_rows)


@mcp.tool()
def sqlserver_list_tables(schema: str = "dbo"):
    """List SQL Server base tables in an allowlisted schema."""
    return adapter.list_tables(schema)


@mcp.tool()
def sqlserver_list_views(schema: str = "dbo"):
    """List SQL Server views in an allowlisted schema."""
    return adapter.list_views(schema)


@mcp.tool()
def sqlserver_describe_table(table: str):
    """Describe one SQL Server table, for example dbo.job_data."""
    return adapter.describe_table(table)


@mcp.tool()
def sqlserver_run_readonly_query(sql: str):
    """Run one clean SELECT/WITH query on SQL Server. Max rows are enforced."""
    return adapter.run_readonly_query(sql, limit=settings.max_rows)


@mcp.tool()
def sqlserver_propose_write(sql: str, preview_select: str = ""):
    """Propose INSERT/UPDATE for human approval. DELETE is disabled. Does not execute."""
    return writes.propose(sql, preview_select=preview_select or None)


@mcp.tool()
def sqlserver_propose_view(view_name: str, select_sql: str, description: str = ""):
    """Propose a clean vw_ view from one SELECT. Does not create it yet."""
    return views.propose(view_name, select_sql, description=description)


if __name__ == "__main__":
    mcp.run(transport="stdio")
