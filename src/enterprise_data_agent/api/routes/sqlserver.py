"""SQL Server Agent API routes (separate from MySQL and Power BI)."""
from .sql_common import make_sql_router

router = make_sql_router("sqlserver", "SQL Server Agent")
