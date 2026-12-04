"""LangGraph agent entry point.

Connects only enabled MCP modules. Each module remains a separate server
process with its own credentials and safety switches.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path

from ..config import Settings
from .memory import ConversationMemoryStore
from .prompts import SYSTEM_PROMPT

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _server_config(script: str) -> dict:
    env = dict(os.environ)
    src = str(PROJECT_ROOT / "src")
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return {
        "command": sys.executable,
        "args": [str(PROJECT_ROOT / "mcp_servers" / script)],
        "transport": "stdio",
        "env": env,
    }


def build_server_configs(
    settings: Settings, modules: set[str] | None = None
) -> dict[str, dict]:
    """Build MCP configs for all enabled modules or one scoped agent."""
    configs: dict[str, dict] = {}
    if settings.enable_sqlserver and (modules is None or "sqlserver" in modules):
        configs["sqlserver"] = _server_config("sqlserver_server.py")
    if settings.enable_mysql and (modules is None or "mysql" in modules):
        configs["mysql"] = _server_config("mysql_server.py")
    if settings.enable_powerbi and (modules is None or "powerbi" in modules):
        configs["powerbi"] = _server_config("powerbi_server.py")
    if not configs:
        raise RuntimeError("No MCP modules are enabled in .env for this agent")
    return configs


async def ask(
    question: str,
    modules: set[str] | None = None,
    *,
    session_id: str | None = None,
    module_name: str = "orchestrator",
) -> str:
    settings = Settings.from_env()
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured")

    from langchain_groq import ChatGroq
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langgraph.prebuilt import create_react_agent

    memory = None
    history: list[tuple[str, str]] = []
    if settings.enable_memory and session_id:
        memory = ConversationMemoryStore(settings.memory_db_path)
        history = memory.history(
            session_id=session_id,
            module=module_name,
            limit=settings.memory_history_limit,
        )

    client = MultiServerMCPClient(build_server_configs(settings, modules))
    tools = await client.get_tools()
    model = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key)
    agent = create_react_agent(model, tools, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({"messages": [*history, ("user", question)]})
    answer = str(result["messages"][-1].content)
    if memory is not None and session_id:
        memory.append_turn(
            session_id=session_id,
            module=module_name,
            question=question,
            answer=answer,
        )
    return answer


def main() -> None:
    parser = argparse.ArgumentParser(description="Enterprise Data Agent")
    parser.add_argument(
        "--module",
        choices=["sqlserver", "mysql", "powerbi", "orchestrator"],
        default="orchestrator",
        help="Agent scope; memory is kept separately for each module",
    )
    parser.add_argument(
        "--session-id",
        default="cli",
        help="Conversation memory session ID (reuse it to remember previous turns)",
    )
    parser.add_argument("question", nargs="+", help="Question for the agent")
    args = parser.parse_args()
    modules = None if args.module == "orchestrator" else {args.module}
    print(
        asyncio.run(
            ask(
                " ".join(args.question),
                modules=modules,
                session_id=args.session_id,
                module_name=args.module,
            )
        )
    )


if __name__ == "__main__":
    main()
