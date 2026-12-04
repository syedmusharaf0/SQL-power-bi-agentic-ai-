"""FastAPI application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import agent, approvals, audit, mysql, powerbi, sqlserver, system


def create_app() -> FastAPI:
    app = FastAPI(
        title="Enterprise Data Agent API",
        version="0.1.0",
        description="Separate SQL Server, MySQL and Power BI agent APIs.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(system.router)
    app.include_router(sqlserver.router)
    app.include_router(mysql.router)
    app.include_router(powerbi.router)
    app.include_router(agent.router)
    app.include_router(approvals.router)
    app.include_router(audit.router)
    return app


app = create_app()
