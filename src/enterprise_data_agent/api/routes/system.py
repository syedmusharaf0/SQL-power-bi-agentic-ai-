"""System status routes. Returns booleans only, never secrets."""
from fastapi import APIRouter

from ..dependencies import get_settings

router = APIRouter(prefix="/api/system", tags=["system"])


@router.get("/health")
def health():
    return {"status": "ok", "service": "enterprise-data-agent"}


@router.get("/status")
def status():
    settings = get_settings()
    return {
        "environment": "local",
        "modules": {
            "sqlserver": {
                "enabled": settings.enable_sqlserver,
                "configured": bool(settings.sqlserver.connection_string),
            },
            "mysql": {
                "enabled": settings.enable_mysql,
                "configured": bool(settings.mysql.database and settings.mysql.user),
            },
            "powerbi": {
                "enabled": settings.enable_powerbi,
                "configured": bool(
                    settings.powerbi.workspace_id
                    and settings.powerbi.dataset_id
                    and settings.powerbi.tenant_id
                    and settings.powerbi.client_id
                ),
            },
        },
        "safety": {
            "allow_writes": settings.allow_writes,
            "allow_ddl": settings.allow_ddl,
            "powerbi_allow_refresh": settings.powerbi.allow_refresh,
            "delete_sql_enabled": False,
            "memory_enabled": settings.enable_memory,
            "memory_history_limit": settings.memory_history_limit,
            "max_rows": settings.max_rows,
            "max_affected_rows": settings.max_affected_rows,
        },
    }
