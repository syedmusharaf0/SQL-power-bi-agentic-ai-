import tempfile
import unittest
from pathlib import Path

from enterprise_data_agent.approvals import ApprovalStore
from enterprise_data_agent.audit import AuditLogger
from enterprise_data_agent.sql.views import ViewService


class FakeAdapter:
    dialect = "mysql"
    default_schema = "enterprise_demo"

    def __init__(self):
        self.executed = []

    def get_view_definition(self, view):
        return None

    def run_readonly_query(self, sql, limit=100):
        return [{"job_no": "1001", "total_cost": 5000}]

    def create_or_replace_view_sql(self, view, select_sql):
        return f"CREATE OR REPLACE VIEW `{view}` AS {select_sql}"

    def drop_view_sql(self, view):
        return f"DROP VIEW IF EXISTS `{view}`"

    def execute_ddl(self, sql):
        self.executed.append(sql)


class ViewServiceTests(unittest.TestCase):
    def test_propose_approve_execute_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ApprovalStore(str(Path(tmp) / "approvals.sqlite3"))
            audit = AuditLogger(str(Path(tmp) / "audit.jsonl"))
            adapter = FakeAdapter()
            service = ViewService(adapter, store, audit, allow_ddl=True)
            proposal = service.propose(
                "vw_project_cost",
                "SELECT job_no, SUM(acc_amt) AS total_cost FROM job_data GROUP BY job_no",
            )
            self.assertEqual(proposal["status"], "pending")
            with self.assertRaises(PermissionError):
                service.execute_approved(proposal["id"], approver="syed")
            store.approve(proposal["id"], "syed")
            result = service.execute_approved(proposal["id"], approver="syed")
            self.assertEqual(result["status"], "executed")
            self.assertIn("CREATE OR REPLACE VIEW", adapter.executed[0])


if __name__ == "__main__":
    unittest.main()
