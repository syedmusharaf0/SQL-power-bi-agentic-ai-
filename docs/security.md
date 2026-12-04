# Security model

## Defaults

- `ALLOW_WRITES=false`
- `ALLOW_DDL=false`
- `POWERBI_ALLOW_REFRESH=false`
- Read tools accept one SELECT/WITH statement only.
- DELETE is disabled completely. UPDATE proposals require WHERE and reject WHERE 1=1.
- View names must start with `vw_`.
- The agent cannot approve or execute its own proposals.

## Database users

Use separate least-privilege users:

- Agent read user: SELECT on approved schemas/tables/views only.
- Admin write user: INSERT/UPDATE only where required. Do not grant DELETE.
- Admin DDL user: CREATE/ALTER VIEW only in approved schemas. Do not grant DROP.
- Never use `sa`, MySQL `root`, or a personal admin account for the agent.

## Secrets

Local development uses `.env`, ignored by Git. Production must use a secret
manager such as Azure Key Vault, AWS Secrets Manager or Kubernetes secrets.
Prefer certificates or managed identity over long-lived client secrets.

## Audit

Every proposal, execution, failure, DAX run and refresh request is written to
the audit log. Secret-like fields are redacted. Ship audit logs to your SIEM
in production and make them tamper-evident.
