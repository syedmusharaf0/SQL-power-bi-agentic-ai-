"""Scoped agent routes.

Each agent page calls its own module scope, so the Power BI Agent cannot use
SQL tools and each SQL Agent cannot use the other database.
"""
import uuid

from fastapi import APIRouter, HTTPException

from ...agent.main import ask
from ..schemas import AgentRequest

router = APIRouter(prefix="/api/agent", tags=["Agents"])
ALLOWED_MODULES = {"sqlserver", "mysql", "powerbi", "orchestrator"}


@router.post("/{module}/ask")
async def ask_agent(module: str, request: AgentRequest):
    if module not in ALLOWED_MODULES:
        raise HTTPException(status_code=404, detail=f"Unknown agent: {module}")
    modules = None if module == "orchestrator" else {module}
    session_id = request.session_id or uuid.uuid4().hex
    try:
        answer = await ask(
            request.question,
            modules=modules,
            session_id=session_id,
            module_name=module,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"module": module, "session_id": session_id, "answer": answer}
