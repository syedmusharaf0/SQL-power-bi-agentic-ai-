import { SqlAgentPage } from "../sql/SqlAgentPage";

export function SqlServerPage() {
  return (
    <SqlAgentPage
      module="sqlserver"
      title="SQL Server Agent"
      description="Separate SQL Server workspace for schema discovery, clean queries, controlled writes and view creation."
      examples={[
        "List SQL Server tables and views related to job cost.",
        "Check duplicate job numbers. Do not change data.",
        "Propose a clean dbo.vw_project_cost view.",
      ]}
      defaultQuery={"SELECT TOP 20 job_no, acc_amt\nFROM dbo.job_data\nORDER BY vr_date DESC"}
    />
  );
}
