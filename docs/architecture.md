# Architecture

## Modules stay separate

| Module | Responsibility | Credentials |
|---|---|---|
| SQL Server MCP | SQL Server schema, reads, write/view proposals | `SQLSERVER_CONN` |
| MySQL MCP | MySQL schema, reads, write/view proposals | `MYSQL_*` |
| Power BI MCP | DAX KPIs, refresh, metadata | `POWERBI_*`, `ENTRA_*` |
| LangGraph agent | Routing, reasoning, tool selection | `GROQ_API_KEY` |
| Admin CLI | Human approval and execution | Local operator identity |

Each MCP server runs as its own process. Disable any module in `.env`
without changing code.

## Data flow

1. User asks a question.
2. LangGraph routes raw-data work to SQL Server/MySQL and KPI work to Power BI.
3. Read tools validate SQL/DAX and enforce row/time limits.
4. INSERT/UPDATE and view requests become proposals with preview information.
   DELETE/DROP are disabled. Conversation memory is stored per module/session
   and supplies at least the previous 10 turns to follow-up questions.
5. Human approves in the admin CLI.
6. Admin execution re-validates, runs in a transaction where applicable,
   checks affected rows, and writes an audit record.
7. Power BI refresh can be requested after an approved write when enabled.

## Enterprise extensions

- Replace SQLite approvals with Postgres and a web approval UI.
- Put MCP servers behind an authenticated gateway.
- Add SSO/OAuth, RBAC, row/column security and PII masking.
- Add LangSmith tracing, evaluation datasets and cost limits.
- Deploy with Docker/Kubernetes, CI/CD and dev/test/prod environments.
