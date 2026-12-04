"""Approval routes for the governance UI.

Production deployments must put authentication and RBAC in front of these
routes. The approver field is an operator label for local use, not identity
proof.
"""
from fastapi import APIRouter, HTTPException

from ..dependencies import get_approvals, get_view_service, get_write_service
from ..schemas import ApprovalActionRequest

router = APIRouter(prefix="/api/approvals", tags=["Approvals"])


def _call(fn):
    try:
        return fn()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("")
def list_approvals(status: str | None = None):
    return {"rows": get_approvals().list(status)}


@router.get("/{proposal_id}")
def get_approval(proposal_id: str):
    return _call(lambda: get_approvals().get(proposal_id))


@router.post("/{proposal_id}/approve")
def approve(proposal_id: str, request: ApprovalActionRequest):
    return _call(lambda: get_approvals().approve(proposal_id, request.approver))


@router.post("/{proposal_id}/reject")
def reject(proposal_id: str, request: ApprovalActionRequest):
    return _call(lambda: get_approvals().reject(proposal_id, request.approver))


@router.post("/{proposal_id}/execute")
def execute(proposal_id: str, request: ApprovalActionRequest):
    def run():
        proposal = get_approvals().get(proposal_id)
        if proposal["kind"] == "create_view":
            return get_view_service(proposal["target"]).execute_approved(
                proposal_id, approver=request.approver
            )
        return get_write_service(proposal["target"]).execute_approved(
            proposal_id, approver=request.approver
        )
    return _call(run)
