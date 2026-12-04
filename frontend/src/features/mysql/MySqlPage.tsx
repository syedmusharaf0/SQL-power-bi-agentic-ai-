import { SqlAgentPage } from "../sql/SqlAgentPage";

export function MySqlPage() {
  return (
    <SqlAgentPage
      module="mysql"
      title="MySQL Agent"
      description="Separate MySQL workspace for schema discovery, clean queries, controlled writes and view creation."
      examples={[
        "List MySQL tables and views related to project cost.",
        "Show duplicate job numbers. Do not change data.",
        "Propose a clean vw_project_cost view.",
      ]}
      defaultQuery={"SELECT job_no, SUM(acc_amt) AS total_job_cost\nFROM job_data\nGROUP BY job_no\nORDER BY total_job_cost DESC\nLIMIT 20"}
    />
  );
}
