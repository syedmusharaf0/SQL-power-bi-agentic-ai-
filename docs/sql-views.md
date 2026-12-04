# Clean SQL view workflow

The agent designs views; a human approves creation.

## Naming

- SQL Server: `dbo.vw_project_cost`
- MySQL: `vw_project_cost`
- Use explicit columns. Avoid `SELECT *` in production views.
- One view, one business purpose. Document grain, filters and joins.

## Example proposal

```sql
SELECT
    j.job_no,
    m.project_name,
    SUM(j.acc_amt) AS total_job_cost
FROM job_data AS j
JOIN job_master AS m
  ON m.job_no = j.job_no
GROUP BY j.job_no, m.project_name
```

The system previews sample rows, captures any previous view definition,
and waits for approval. There is no DROP rollback because delete is disabled.

## Execute after approval

```powershell
$env:ALLOW_DDL="true"
$env:PYTHONPATH="src"
python -m enterprise_data_agent.admin list
python -m enterprise_data_agent.admin approve <proposal-id> --approver syed
python -m enterprise_data_agent.admin execute <proposal-id> --approver syed
```

SQL Server uses `CREATE OR ALTER VIEW`. MySQL uses
`CREATE OR REPLACE VIEW`.
