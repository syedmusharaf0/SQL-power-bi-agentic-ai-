import unittest

from enterprise_data_agent.agent.prompts import SYSTEM_PROMPT


class PromptTests(unittest.TestCase):
    def test_prompt_requires_memory_and_no_delete(self):
        self.assertIn("previous 10 turns", SYSTEM_PROMPT)
        self.assertIn("DELETE is disabled completely", SYSTEM_PROMPT)
        self.assertIn("Never propose", SYSTEM_PROMPT)
        self.assertIn("propose_write", SYSTEM_PROMPT)
        self.assertIn("Never mix SQL Server and MySQL objects", SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main()
