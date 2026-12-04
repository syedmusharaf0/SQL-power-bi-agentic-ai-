"""Factory for separate SQL module routers.

SQL Server and MySQL get different prefixes, tags and adapters. Shared code
only avoids repeating identical endpoint shapes.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..dependencies import get_settings, get_sql_adapter, get_view_service, get_write_service
from ..schemas import QueryRequest, ViewProposalRequest, WriteProposalRequest


def _call(fn):
    try:
        return fn()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def make_sql_router(module: str, title: str) -> APIRouter:
    router = APIRouter(prefix=f"/api/{module}", tags=[title])

    @router.get("/tables")
    def tables():
        return {"rows": _call(lambda: get_sql_adapter(module).list_tables())}

    @router.get("/views")
    def views():
        return {"rows": _call(lambda: get_sql_adapter(module).list_views())}

    @router.get("/schema")
    def schema(keyword: str = ""):
        settings = get_settings()
        return {"rows": _call(lambda: get_sql_adapter(module).search_schema(keyword, settings.max_rows))}

    @router.get("/describe")
    def describe(table: str):
        return {"rows": _call(lambda: get_sql_adapter(module).describe_table(table))}

    @router.post("/query")
    def query(request: QueryRequest):
        settings = get_settings()
        rows = _call(lambda: get_sql_adapter(module).run_readonly_query(request.sql, settings.max_rows))
        return {"rows": rows, "row_count": len(rows)}

    @router.post("/proposals/write")
    def propose_write(request: WriteProposalRequest):
        return _call(lambda: get_write_service(module).propose(
            request.sql, requested_by="web-ui", preview_select=request.preview_select
        ))

    @router.post("/proposals/view")
    def propose_view(request: ViewProposalRequest):
        return _call(lambda: get_view_service(module).propose(
            request.view_name, request.select_sql,
            description=request.description, requested_by="web-ui",
        ))

    return router
