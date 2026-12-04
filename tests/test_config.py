import os
import unittest
from unittest.mock import patch

from enterprise_data_agent.config import Settings


class ConfigTests(unittest.TestCase):
    def test_separate_module_settings(self):
        env = {
            "ENABLE_MYSQL_MCP": "true",
            "ENABLE_SQLSERVER_MCP": "false",
            "MYSQL_DATABASE": "enterprise_demo",
            "POWERBI_WORKSPACE_ID": "workspace-1",
            "ALLOW_DDL": "false",
            "MEMORY_HISTORY_LIMIT": "2",
        }
        with patch.dict(os.environ, env, clear=True):
            settings = Settings.from_env()
        self.assertTrue(settings.enable_mysql)
        self.assertFalse(settings.enable_sqlserver)
        self.assertEqual(settings.mysql.database, "enterprise_demo")
        self.assertEqual(settings.powerbi.workspace_id, "workspace-1")
        self.assertFalse(settings.allow_ddl)
        self.assertTrue(settings.enable_memory)
        # Minimum is 20 messages = previous 10 user/assistant turns.
        self.assertEqual(settings.memory_history_limit, 20)


if __name__ == "__main__":
    unittest.main()
