# Enterprise Data Agent

Enterprise LangGraph + MCP data agent with **separate modules** for:

- **SQL Server** — schema discovery, clean read queries, controlled INSERT/UPDATE proposals, view creation
- **MySQL** — schema discovery, clean read queries, controlled INSERT/UPDATE proposals, view creation
- **Power BI** — governed DAX queries, refresh, refresh status, workspace/dataset/report metadata

The agent can read and propose changes. It cannot approve its own writes.
DELETE is disabled completely: the agent must not delete data or views.
Conversation memory is persistent per agent session and remembers at least
the previous 10 turns by default.
INSERT / UPDATE and CREATE VIEW go through preview, human approval,
transaction/audit controls, and an admin execution step.

## Architecture

```text
React frontend (clear sidebar)
  Overview | SQL Server Agent | MySQL Agent | Power BI Agent
  Approvals | Audit Log | Settings
      -> FastAPI (separate routes per agent)
          -> LangGraph scoped agent
              -> SQL Server MCP server  -> SQL Server
              -> MySQL MCP server       -> MySQL
              -> Power BI MCP server    -> Power BI Service semantic model

Human approver
  -> Approvals UI / Admin CLI -> approved write / view execution -> audit log
```

## Repository layout

```text
frontend/            React + TypeScript + Vite professional UI
src/enterprise_data_agent/
  api/               FastAPI app with separate agent routes
  config.py          Environment settings, separated by module
  audit.py           JSONL audit log with secret redaction
  approvals.py       SQLite approval store
  agent/memory.py    Persistent per-agent conversation memory
  sql/               SQL Server + MySQL adapters, guard, writes, views
  powerbi/           Power BI REST client + DAX validation
  agent/             LangGraph agent entry point
  admin.py           Human approval / execution CLI
mcp_servers/         One MCP server per module
tests/               Unit tests (no live database needed)
docs/                Architecture, security, Power BI and view guides
examples/            Demo seed data and example questions
```

## Quick start (Cursor)

```powershell
git clone <your-repo-url>
cd enterprise-data-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` locally. Never commit `.env`.

Run tests:

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

Run the full app in two terminals:

```powershell
# Terminal 1 — FastAPI backend
$env:PYTHONPATH="src"
uvicorn enterprise_data_agent.api.app:app --reload --port 8000

# Terminal 2 — React frontend
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The sidebar separates Overview, SQL Server Agent,
MySQL Agent, Power BI Agent, Approvals, Audit Log and Settings.

Ask the agent from CLI if preferred:

```powershell
$env:PYTHONPATH="src"
python -m enterprise_data_agent.agent.main "List MySQL tables and show top projects by job cost from Power BI"
```

## Enable only what you use

In `.env`:

```env
ENABLE_SQLSERVER_MCP=true
ENABLE_MYSQL_MCP=true
ENABLE_POWERBI_MCP=true
ALLOW_WRITES=false
ALLOW_DDL=false
POWERBI_ALLOW_REFRESH=false
```

Writes, DDL/view creation and Power BI refresh stay disabled until you
explicitly enable them in the environment where the admin step runs.

## Approval flow

1. Agent calls `propose_write` or `propose_view`.
2. System validates SQL, previews rows where possible, stores a proposal.
3. Human reviews:

```powershell
$env:PYTHONPATH="src"
python -m enterprise_data_agent.admin list
python -m enterprise_data_agent.admin approve <proposal-id> --approver syed
python -m enterprise_data_agent.admin execute <proposal-id> --approver syed
```

4. Execution is audited. View proposals keep the previous definition where
   available; there is no DROP rollback because delete is disabled.

## Power BI Desktop

Power BI Desktop builds the model. Publish it to Power BI Service, then put the
workspace ID, dataset ID and Entra app settings in `.env`. See
`docs/power-bi-setup.md`.

## Security

See `docs/security.md`. Short version: least-privilege database users,
read-only by default, no DDL for the agent, human approval for writes/views,
audit every execution, secrets only in `.env` locally or a secret manager in
production.
