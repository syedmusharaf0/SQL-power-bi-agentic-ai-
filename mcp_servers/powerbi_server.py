"""Power BI MCP server. Separate process, separate Entra credentials."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mcp.server.fastmcp import FastMCP

from enterprise_data_agent.audit import AuditLogger
from enterprise_data_agent.config import Settings
from enterprise_data_agent.powerbi.client import PowerBiClient

settings = Settings.from_env()
client = PowerBiClient(settings.powerbi, settings.query_timeout_seconds)
audit = AuditLogger(settings.audit_log_path)
mcp = FastMCP("powerbi")


@mcp.tool()
def powerbi_list_workspaces():
    """List Power BI workspaces visible to the configured app."""
    return client.list_workspaces()


@mcp.tool()
def powerbi_list_datasets():
    """List datasets/semantic models in the configured workspace."""
    return client.list_datasets()


@mcp.tool()
def powerbi_list_reports():
    """List reports in the configured workspace."""
    return client.list_reports()


@mcp.tool()
def powerbi_get_dataset():
    """Get metadata for the configured dataset/semantic model."""
    return client.get_dataset()


@mcp.tool()
def powerbi_run_dax_query(dax: str):
    """Run one read-only EVALUATE/DEFINE DAX query for governed KPIs."""
    rows = client.execute_dax(dax)
    audit.log("powerbi_dax_executed", rows=len(rows))
    return rows


@mcp.tool()
def powerbi_refresh_dataset():
    """Request dataset refresh. Disabled unless POWERBI_ALLOW_REFRESH=true."""
    result = client.refresh_dataset()
    audit.log("powerbi_refresh_requested")
    return result


@mcp.tool()
def powerbi_get_refresh_status():
    """Get latest Power BI dataset refresh status."""
    return client.get_latest_refresh_status()


if __name__ == "__main__":
    mcp.run(transport="stdio")
