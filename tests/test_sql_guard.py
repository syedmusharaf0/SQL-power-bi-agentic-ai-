import unittest

from enterprise_data_agent.sql.guard import (
    SqlGuardError, validate_readonly_sql, validate_view_name, validate_write_sql,
)


class SqlGuardTests(unittest.TestCase):
    def test_readonly_select_ok(self):
        self.assertEqual(validate_readonly_sql("SELECT job_no FROM job_data;"),
                         "SELECT job_no FROM job_data")

    def test_readonly_blocks_delete(self):
        with self.assertRaises(SqlGuardError):
            validate_readonly_sql("DELETE FROM job_data WHERE job_no='1'")

    def test_readonly_blocks_multiple_statements(self):
        with self.assertRaises(SqlGuardError):
            validate_readonly_sql("SELECT 1; SELECT 2")

    def test_update_requires_where(self):
        with self.assertRaises(SqlGuardError):
            validate_write_sql("UPDATE job_data SET acc_amt=0")

    def test_update_with_where_ok(self):
        sql = "UPDATE job_data SET acc_amt=10 WHERE job_no='1001'"
        self.assertEqual(validate_write_sql(sql), sql)

    def test_insert_ok(self):
        sql = "INSERT INTO job_data (job_no, acc_amt) VALUES ('1002', 10)"
        self.assertEqual(validate_write_sql(sql), sql)

    def test_delete_proposal_is_disabled(self):
        with self.assertRaisesRegex(SqlGuardError, "DELETE is disabled"):
            validate_write_sql("DELETE FROM job_data WHERE job_no='1001'")

    def test_view_name_must_start_vw(self):
        with self.assertRaises(SqlGuardError):
            validate_view_name("dbo.project_cost", "dbo")
        self.assertEqual(validate_view_name("dbo.vw_project_cost", "dbo"),
                         ("dbo", "vw_project_cost"))


if __name__ == "__main__":
    unittest.main()
