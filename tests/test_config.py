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
        }
        with patch.dict(os.environ, env, clear=True):
            settings = Settings.from_env()
        self.assertTrue(settings.enable_mysql)
        self.assertFalse(settings.enable_sqlserver)
        self.assertEqual(settings.mysql.database, "enterprise_demo")
        self.assertEqual(settings.powerbi.workspace_id, "workspace-1")
        self.assertFalse(settings.allow_ddl)


if __name__ == "__main__":
    unittest.main()
