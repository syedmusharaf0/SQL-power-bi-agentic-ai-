"""Environment configuration.

Settings are separated by module so SQL Server, MySQL and Power BI can be
enabled, credentialed and deployed independently.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


def _bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def load_dotenv_if_present() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


@dataclass(frozen=True)
class SqlServerSettings:
    connection_string: str = ""
    default_schema: str = "dbo"
    allowed_schemas: tuple[str, ...] = ("dbo",)


@dataclass(frozen=True)
class MySqlSettings:
    host: str = "127.0.0.1"
    port: int = 3306
    database: str = ""
    user: str = ""
    password: str = ""
    ssl_ca: str = ""


@dataclass(frozen=True)
class PowerBiSettings:
    workspace_id: str = ""
    dataset_id: str = ""
    tenant_id: str = ""
    client_id: str = ""
    client_secret: str = ""
    allow_refresh: bool = False


@dataclass(frozen=True)
class Settings:
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    enable_sqlserver: bool = True
    enable_mysql: bool = True
    enable_powerbi: bool = True
    max_rows: int = 100
    query_timeout_seconds: int = 30
    audit_log_path: str = "data/audit.jsonl"
    approval_db_path: str = "data/approvals.sqlite3"
    enable_memory: bool = True
    memory_db_path: str = "data/memory.sqlite3"
    # 40 messages = at least the last 20 user/assistant turns.
    memory_history_limit: int = 40
    allow_writes: bool = False
    allow_ddl: bool = False
    max_affected_rows: int = 1000
    sqlserver: SqlServerSettings = SqlServerSettings()
    mysql: MySqlSettings = MySqlSettings()
    powerbi: PowerBiSettings = PowerBiSettings()

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv_if_present()
        allowed = tuple(
            part.strip()
            for part in os.getenv("SQLSERVER_ALLOWED_SCHEMAS", "dbo").split(",")
            if part.strip()
        ) or ("dbo",)
        return cls(
            groq_api_key=os.getenv("GROQ_API_KEY", ""),
            groq_model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            enable_sqlserver=_bool("ENABLE_SQLSERVER_MCP", True),
            enable_mysql=_bool("ENABLE_MYSQL_MCP", True),
            enable_powerbi=_bool("ENABLE_POWERBI_MCP", True),
            max_rows=_int("MAX_ROWS", 100),
            query_timeout_seconds=_int("QUERY_TIMEOUT_SECONDS", 30),
            audit_log_path=os.getenv("AUDIT_LOG_PATH", "data/audit.jsonl"),
            approval_db_path=os.getenv("APPROVAL_DB_PATH", "data/approvals.sqlite3"),
            enable_memory=_bool("ENABLE_MEMORY", True),
            memory_db_path=os.getenv("MEMORY_DB_PATH", "data/memory.sqlite3"),
            # Never go below 20 messages (10 previous turns) when memory is on.
            memory_history_limit=max(20, min(_int("MEMORY_HISTORY_LIMIT", 40), 100)),
            allow_writes=_bool("ALLOW_WRITES", False),
            allow_ddl=_bool("ALLOW_DDL", False),
            max_affected_rows=_int("MAX_AFFECTED_ROWS", 1000),
            sqlserver=SqlServerSettings(
                connection_string=os.getenv("SQLSERVER_CONN", ""),
                default_schema=os.getenv("SQLSERVER_DEFAULT_SCHEMA", "dbo"),
                allowed_schemas=allowed,
            ),
            mysql=MySqlSettings(
                host=os.getenv("MYSQL_HOST", "127.0.0.1"),
                port=_int("MYSQL_PORT", 3306),
                database=os.getenv("MYSQL_DATABASE", ""),
                user=os.getenv("MYSQL_USER", ""),
                password=os.getenv("MYSQL_PASSWORD", ""),
                ssl_ca=os.getenv("MYSQL_SSL_CA", ""),
            ),
            powerbi=PowerBiSettings(
                workspace_id=os.getenv("POWERBI_WORKSPACE_ID", ""),
                dataset_id=os.getenv("POWERBI_DATASET_ID", ""),
                tenant_id=os.getenv("ENTRA_TENANT_ID", ""),
                client_id=os.getenv("ENTRA_CLIENT_ID", ""),
                client_secret=os.getenv("ENTRA_CLIENT_SECRET", ""),
                allow_refresh=_bool("POWERBI_ALLOW_REFRESH", False),
            ),
        )
