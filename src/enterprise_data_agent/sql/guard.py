"""SQL validation guard.

This is defence in depth, not a replacement for least-privilege database
users. Read tools accept one SELECT/WITH statement. Write proposals accept
one INSERT or UPDATE statement, with WHERE required for UPDATE. DELETE is
disabled completely. DDL is never accepted through the write path; views use
the view workflow.
"""
from __future__ import annotations

import re

IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
BLOCKED_READ = {
    "insert", "update", "delete", "merge", "create", "alter", "drop",
    "truncate", "exec", "execute", "grant", "revoke", "into",
}
BLOCKED_WRITE = {
    "delete", "merge", "create", "alter", "drop", "truncate", "exec",
    "execute", "grant", "revoke",
}


class SqlGuardError(ValueError):
    pass


def clean_single_statement(sql: str) -> str:
    cleaned = (sql or "").strip().rstrip(";").strip()
    if not cleaned:
        raise SqlGuardError("SQL is empty")
    if ";" in cleaned:
        raise SqlGuardError("Only one SQL statement is allowed")
    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        raise SqlGuardError("SQL comments are not allowed")
    return cleaned


def _words(sql: str) -> set[str]:
    return set(re.findall(r"[A-Za-z_]+", sql.lower()))


def validate_readonly_sql(sql: str) -> str:
    cleaned = clean_single_statement(sql)
    first = cleaned.split(None, 1)[0].lower()
    if first not in {"select", "with"}:
        raise SqlGuardError("Only SELECT / WITH queries are allowed")
    blocked = _words(cleaned) & BLOCKED_READ
    if blocked:
        raise SqlGuardError(f"Blocked keyword in read query: {sorted(blocked)[0]}")
    return cleaned


def validate_write_sql(sql: str) -> str:
    cleaned = clean_single_statement(sql)
    first = cleaned.split(None, 1)[0].lower()
    if first == "delete":
        raise SqlGuardError("DELETE is disabled; this agent must not delete data")
    if first not in {"insert", "update"}:
        raise SqlGuardError("Only INSERT / UPDATE proposals are allowed")
    blocked = _words(cleaned) & BLOCKED_WRITE
    if blocked:
        raise SqlGuardError(f"Blocked keyword in write: {sorted(blocked)[0]}")
    if first == "update":
        lowered = cleaned.lower()
        if " where " not in f" {lowered} ":
            raise SqlGuardError("UPDATE must have a WHERE clause")
        if re.search(r"where\s+(1\s*=\s*1|true)\b", lowered):
            raise SqlGuardError("WHERE 1=1 / WHERE TRUE is not allowed")
    return cleaned


def validate_identifier(name: str, *, label: str = "identifier") -> str:
    if not IDENTIFIER.match(name or ""):
        raise SqlGuardError(f"Invalid {label}: {name!r}")
    return name


def parse_qualified_name(name: str, default_schema: str) -> tuple[str, str]:
    parts = [part.strip().strip("[]`") for part in (name or "").split(".")]
    if len(parts) == 1:
        schema, obj = default_schema, parts[0]
    elif len(parts) == 2:
        schema, obj = parts
    else:
        raise SqlGuardError(f"Invalid qualified name: {name!r}")
    return validate_identifier(schema, label="schema"), validate_identifier(obj, label="object")


def validate_view_name(name: str, default_schema: str) -> tuple[str, str]:
    schema, view = parse_qualified_name(name, default_schema)
    if not view.lower().startswith("vw_"):
        raise SqlGuardError("View names must start with vw_")
    return schema, view
