import tempfile
import unittest
from pathlib import Path

from enterprise_data_agent.approvals import ApprovalStore


class ApprovalTests(unittest.TestCase):
    def test_status_transitions(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ApprovalStore(str(Path(tmp) / "approvals.sqlite3"))
            proposal = store.create(kind="write", target="mysql",
                                    payload={"sql": "UPDATE t SET x=1 WHERE id=1"},
                                    preview={}, requested_by="agent")
            with self.assertRaises(ValueError):
                store.mark_executed(proposal["id"])
            store.approve(proposal["id"], "syed")
            executed = store.mark_executed(proposal["id"])
            self.assertEqual(executed["status"], "executed")


if __name__ == "__main__":
    unittest.main()
