import unittest

try:
    from fastapi.testclient import TestClient
    from enterprise_data_agent.api.app import create_app
except ImportError:
    TestClient = None


@unittest.skipIf(TestClient is None, "FastAPI is not installed")
class ApiRouteTests(unittest.TestCase):
    def test_health_and_separate_routes(self):
        client = TestClient(create_app())
        self.assertEqual(client.get("/api/system/health").status_code, 200)
        paths = client.get("/openapi.json").json()["paths"]
        self.assertIn("/api/sqlserver/query", paths)
        self.assertIn("/api/mysql/query", paths)
        self.assertIn("/api/powerbi/dax", paths)
        self.assertIn("/api/agent/{module}/ask", paths)


if __name__ == "__main__":
    unittest.main()
