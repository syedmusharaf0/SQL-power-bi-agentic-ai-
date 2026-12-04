"""Power BI Agent API routes (separate from SQL agents)."""
from fastapi import APIRouter, HTTPException

from ...powerbi.client import PowerBiError
from ..dependencies import get_audit, get_powerbi_client
from ..schemas import DaxRequest

router = APIRouter(prefix="/api/powerbi", tags=["Power BI Agent"])


def _call(fn):
    try:
        return fn()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (ValueError, PowerBiError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/workspaces")
def workspaces():
    return {"rows": _call(lambda: get_powerbi_client().list_workspaces())}


@router.get("/datasets")
def datasets():
    return {"rows": _call(lambda: get_powerbi_client().list_datasets())}


@router.get("/reports")
def reports():
    return {"rows": _call(lambda: get_powerbi_client().list_reports())}


@router.get("/dataset")
def dataset():
    return _call(lambda: get_powerbi_client().get_dataset())


@router.post("/dax")
def dax(request: DaxRequest):
    rows = _call(lambda: get_powerbi_client().execute_dax(request.dax))
    get_audit().log("powerbi_dax_executed", rows=len(rows), source="web-ui")
    return {"rows": rows, "row_count": len(rows)}


@router.post("/refresh")
def refresh():
    result = _call(lambda: get_powerbi_client().refresh_dataset())
    get_audit().log("powerbi_refresh_requested", source="web-ui")
    return result


@router.get("/refresh-status")
def refresh_status():
    return _call(lambda: get_powerbi_client().get_latest_refresh_status())
