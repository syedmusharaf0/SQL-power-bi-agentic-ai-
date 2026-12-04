"""MySQL Agent API routes (separate from SQL Server and Power BI)."""
from .sql_common import make_sql_router

router = make_sql_router("mysql", "MySQL Agent")
