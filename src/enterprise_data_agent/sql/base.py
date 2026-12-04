"""Shared SQL adapter contract.

SQL Server and MySQL implement the same clean interface, but keep their own
connection, metadata queries and DDL syntax in separate modules.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import Any, Iterator

from .guard import validate_readonly_sql


class BaseSqlAdapter(ABC):
    dialect = "base"
    default_schema = ""

    @abstractmethod
    @contextmanager
    def connect(self) -> Iterator[Any]:
        raise NotImplementedError

    @abstractmethod
    def search_schema(self, keyword: str, limit: int = 100) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def list_tables(self, schema: str | None = None) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def list_views(self, schema: str | None = None) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def describe_table(self, table: str) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def get_view_definition(self, view: str) -> str | None:
        raise NotImplementedError

    @abstractmethod
    def create_or_replace_view_sql(self, view: str, select_sql: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def drop_view_sql(self, view: str) -> str:
        raise NotImplementedError

    def query_all(self, sql: str, params: tuple[Any, ...] = (), limit: int = 100) -> list[dict[str, Any]]:
        with self.connect() as db:
            cursor = db.cursor()
            cursor.execute(sql, params)
            columns = [column[0] for column in cursor.description or []]
            rows = cursor.fetchmany(limit)
            return [dict(zip(columns, row)) for row in rows]

    def run_readonly_query(self, sql: str, limit: int = 100) -> list[dict[str, Any]]:
        return self.query_all(validate_readonly_sql(sql), limit=limit)

    def execute_write(self, sql: str, max_affected_rows: int) -> int:
        """Execute one approved write in a transaction.

        Rolls back when the affected-row count exceeds the configured limit.
        MySQL DDL implicitly commits, so this method is for DML only.
        """
        with self.connect() as db:
            cursor = db.cursor()
            try:
                cursor.execute(sql)
                affected = int(cursor.rowcount if cursor.rowcount is not None else 0)
                if affected > max_affected_rows:
                    db.rollback()
                    raise ValueError(
                        f"Affected rows {affected} exceed limit {max_affected_rows}; rolled back"
                    )
                db.commit()
                return affected
            except Exception:
                try:
                    db.rollback()
                except Exception:
                    pass
                raise

    def execute_ddl(self, sql: str) -> None:
        with self.connect() as db:
            cursor = db.cursor()
            cursor.execute(sql)
            try:
                db.commit()
            except Exception:
                pass
