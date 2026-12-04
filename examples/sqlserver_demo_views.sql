-- Example only. Review table/column names before running in SQL Server.
CREATE OR ALTER VIEW dbo.vw_project_cost AS
SELECT
    j.job_no,
    m.project_name,
    SUM(j.acc_amt) AS total_job_cost
FROM dbo.job_data AS j
JOIN dbo.job_master AS m
    ON m.job_no = j.job_no
GROUP BY
    j.job_no,
    m.project_name;
