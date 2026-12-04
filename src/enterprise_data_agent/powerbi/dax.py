"""DAX validation helpers for the Power BI module."""
from __future__ import annotations

import re


class DaxGuardError(ValueError):
    pass


def validate_dax_query(dax: str) -> str:
    cleaned = (dax or "").strip()
    if not cleaned:
        raise DaxGuardError("DAX query is empty")
    if not cleaned.upper().startswith(("EVALUATE", "DEFINE")):
        raise DaxGuardError("Only EVALUATE / DEFINE DAX queries are allowed")
    if re.search(r"\b(INFO|DMV)\b", cleaned, flags=re.IGNORECASE):
        raise DaxGuardError("INFO / DMV DAX queries are not allowed through this tool")
    return cleaned


def escape_dax_name(name: str) -> str:
    return name.replace("]", "]]")


def top_n_measure_query(*, table: str, column: str, measure: str, top_n: int = 5) -> str:
    """Build a small governed-KPI DAX query from validated names."""
    if top_n < 1 or top_n > 100:
        raise DaxGuardError("top_n must be between 1 and 100")
    table_name = escape_dax_name(table)
    column_name = escape_dax_name(column)
    measure_name = escape_dax_name(measure)
    return (
        f"EVALUATE TOPN({top_n}, "
        f"SUMMARIZECOLUMNS('{table_name}'[{column_name}], "
        f"\"{measure_name}\", [{measure_name}]), "
        f"[{measure_name}], DESC)"
    )
