"""MySQL adapter (separate from SQL Server and Power BI)."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

from ..config import MySqlSettings
from .base import BaseSqlAdapter
from .guard import parse_qualified_name, validate_readonly_sql, validate_view_name


class MySqlAdapter(BaseSqlAdapter):
    dialect = "mysql"

    def __init__(self, settings: MySqlSettings, timeout_seconds: int = 30) -> None:
        self.settings = settings
        self.default_schema = settings.database
        self.timeout_seconds = timeout_seconds

    @contextmanager
    def connect(self) -> Iterator[Any]:
        if not self.settings.database or not self.settings.user:
            raise RuntimeError("MYSQL_DATABASE and MYSQL_USER are not configured")
        import pymysql

        kwargs: dict[str, Any] = {
            "host": self.settings.host,
            "port": self.settings.port,
            "database": self.settings.database,
            "user": self.settings.user,
            "password": self.settings.password,
            "connect_timeout": self.timeout_seconds,
            "read_timeout": self.timeout_seconds,
            "write_timeout": self.timeout_seconds,
            "autocommit": False,
        }
        if self.settings.ssl_ca:
            kwargs["ssl"] = {"ca": self.settings.ssl_ca}
        db = pymysql.connect(**kwargs)
        try:
            yield db
        finally:
            db.close()

    def query_all(self, sql: str, params: tuple[Any, ...] = (), limit: int = 100) -> list[dict[str, Any]]:
        # PyMySQL uses %s placeholders; internal metadata queries use that form.
        with self.connect() as db:
            cursor = db.cursor()
            cursor.execute(sql, params)
            columns = [column[0] for column in cursor.description or []]
            rows = cursor.fetchmany(limit)
            return [dict(zip(columns, row)) for row in rows]

    def search_schema(self, keyword: str, limit: int = 100) -> list[dict[str, Any]]:
        pattern = f"%{keyword}%"
        return self.query_all(
            """
            SELECT c.TABLE_SCHEMA AS schema_name, c.TABLE_NAME AS object_name,
                   t.TABLE_TYPE AS object_type, c.COLUMN_NAME AS column_name,
                   c.DATA_TYPE AS data_type
            FROM INFORMATION_SCHEMA.COLUMNS c
            JOIN INFORMATION_SCHEMA.TABLES t
              ON t.TABLE_SCHEMA = c.TABLE_SCHEMA
             AND t.TABLE_NAME = c.TABLE_NAME
            WHERE c.TABLE_SCHEMA = DATABASE()
              AND (c.TABLE_NAME LIKE %s OR c.COLUMN_NAME LIKE %s)
            ORDER BY c.TABLE_NAME, c.ORDINAL_POSITION
            """,
            (pattern, pattern),
            limit=limit,
        )

    def list_tables(self, schema: str | None = None) -> list[dict[str, Any]]:
        return self.query_all(
            "SELECT TABLE_SCHEMA AS schema_name, TABLE_NAME AS table_name "
            "FROM INFORMATION_SCHEMA.TABLES "
            "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME",
            limit=1000,
        )

    def list_views(self, schema: str | None = None) -> list[dict[str, Any]]:
        return self.query_all(
            "SELECT TABLE_SCHEMA AS schema_name, TABLE_NAME AS view_name "
            "FROM INFORMATION_SCHEMA.VIEWS WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME",
            limit=1000,
        )

    def describe_table(self, table: str) -> list[dict[str, Any]]:
        _schema, obj = parse_qualified_name(table, self.default_schema or "db")
        return self.query_all(
            """
            SELECT COLUMN_NAME AS column_name, DATA_TYPE AS data_type,
                   IS_NULLABLE AS is_nullable, ORDINAL_POSITION AS position,
                   COLUMN_KEY AS column_key
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s
            ORDER BY ORDINAL_POSITION
            """,
            (obj,),
            limit=1000,
        )

    def get_view_definition(self, view: str) -> str | None:
        _schema, obj = parse_qualified_name(view, self.default_schema or "db")
        rows = self.query_all(
            "SELECT VIEW_DEFINITION AS definition FROM INFORMATION_SCHEMA.VIEWS "
            "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s",
            (obj,),
            limit=1,
        )
        return rows[0]["definition"] if rows else None

    def create_or_replace_view_sql(self, view: str, select_sql: str) -> str:
        _schema, obj = validate_view_name(view, self.default_schema or "db")
        return f"CREATE OR REPLACE VIEW `{obj}` AS\n{validate_readonly_sql(select_sql)}"

    def drop_view_sql(self, view: str) -> str:
        _schema, obj = validate_view_name(view, self.default_schema or "db")
        return f"DROP VIEW IF EXISTS `{obj}`"
