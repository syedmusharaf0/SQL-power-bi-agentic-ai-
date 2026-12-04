"""SQL Server adapter (separate from MySQL and Power BI)."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

from ..config import SqlServerSettings
from .base import BaseSqlAdapter
from .guard import parse_qualified_name, validate_readonly_sql, validate_view_name


class SqlServerAdapter(BaseSqlAdapter):
    dialect = "sqlserver"

    def __init__(self, settings: SqlServerSettings, timeout_seconds: int = 30) -> None:
        self.settings = settings
        self.default_schema = settings.default_schema
        self.timeout_seconds = timeout_seconds

    @contextmanager
    def connect(self) -> Iterator[Any]:
        if not self.settings.connection_string:
            raise RuntimeError("SQLSERVER_CONN is not configured")
        import pyodbc

        db = pyodbc.connect(self.settings.connection_string, timeout=self.timeout_seconds)
        try:
            yield db
        finally:
            db.close()

    def _check_schema(self, schema: str) -> str:
        if schema not in self.settings.allowed_schemas:
            raise ValueError(f"Schema is not allowlisted: {schema}")
        return schema

    def search_schema(self, keyword: str, limit: int = 100) -> list[dict[str, Any]]:
        pattern = f"%{keyword}%"
        return self.query_all(
            """
            SELECT s.name AS schema_name, o.name AS object_name,
                   o.type_desc AS object_type, c.name AS column_name,
                   t.name AS data_type
            FROM sys.objects o
            JOIN sys.schemas s ON s.schema_id = o.schema_id
            LEFT JOIN sys.columns c ON c.object_id = o.object_id
            LEFT JOIN sys.types t ON t.user_type_id = c.user_type_id
            WHERE o.type IN ('U', 'V')
              AND (o.name LIKE ? OR c.name LIKE ?)
            ORDER BY s.name, o.name, c.column_id
            """,
            (pattern, pattern),
            limit=limit,
        )

    def list_tables(self, schema: str | None = None) -> list[dict[str, Any]]:
        schema = self._check_schema(schema or self.default_schema)
        return self.query_all(
            "SELECT TABLE_SCHEMA AS schema_name, TABLE_NAME AS table_name "
            "FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE' AND TABLE_SCHEMA=? "
            "ORDER BY TABLE_NAME",
            (schema,),
            limit=1000,
        )

    def list_views(self, schema: str | None = None) -> list[dict[str, Any]]:
        schema = self._check_schema(schema or self.default_schema)
        return self.query_all(
            "SELECT TABLE_SCHEMA AS schema_name, TABLE_NAME AS view_name "
            "FROM INFORMATION_SCHEMA.VIEWS WHERE TABLE_SCHEMA=? ORDER BY TABLE_NAME",
            (schema,),
            limit=1000,
        )

    def describe_table(self, table: str) -> list[dict[str, Any]]:
        schema, obj = parse_qualified_name(table, self.default_schema)
        self._check_schema(schema)
        return self.query_all(
            """
            SELECT COLUMN_NAME AS column_name, DATA_TYPE AS data_type,
                   IS_NULLABLE AS is_nullable, ORDINAL_POSITION AS position
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA=? AND TABLE_NAME=?
            ORDER BY ORDINAL_POSITION
            """,
            (schema, obj),
            limit=1000,
        )

    def get_view_definition(self, view: str) -> str | None:
        schema, obj = parse_qualified_name(view, self.default_schema)
        self._check_schema(schema)
        rows = self.query_all(
            "SELECT OBJECT_DEFINITION(OBJECT_ID(?)) AS definition",
            (f"{schema}.{obj}",),
            limit=1,
        )
        return rows[0]["definition"] if rows else None

    def create_or_replace_view_sql(self, view: str, select_sql: str) -> str:
        schema, obj = validate_view_name(view, self.default_schema)
        self._check_schema(schema)
        return f"CREATE OR ALTER VIEW [{schema}].[{obj}] AS\n{validate_readonly_sql(select_sql)}"

    def drop_view_sql(self, view: str) -> str:
        schema, obj = validate_view_name(view, self.default_schema)
        self._check_schema(schema)
        return f"DROP VIEW IF EXISTS [{schema}].[{obj}]"
