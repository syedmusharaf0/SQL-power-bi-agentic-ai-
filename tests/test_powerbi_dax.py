import unittest

from enterprise_data_agent.powerbi.dax import DaxGuardError, top_n_measure_query, validate_dax_query


class DaxTests(unittest.TestCase):
    def test_evaluate_ok(self):
        self.assertTrue(validate_dax_query("EVALUATE VALUES(Dim_Job)").startswith("EVALUATE"))

    def test_non_dax_blocked(self):
        with self.assertRaises(DaxGuardError):
            validate_dax_query("SELECT * FROM job_data")

    def test_top_n_query(self):
        dax = top_n_measure_query(table="Dim_Job", column="Project Name",
                                  measure="Total Job Cost", top_n=5)
        self.assertIn("TOPN(5", dax)
        self.assertIn("[Total Job Cost]", dax)


if __name__ == "__main__":
    unittest.main()
