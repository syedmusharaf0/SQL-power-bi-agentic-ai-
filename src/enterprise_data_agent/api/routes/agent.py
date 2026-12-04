"""Scoped agent routes.

Each agent page calls its own module scope, so the Power BI Agent cannot use
SQL tools and each SQL Agent cannot use the other database.
"""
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
    try:
        answer = await ask(request.question, modules=modules)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"module": module, "answer": answer}
