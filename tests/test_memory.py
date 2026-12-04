import tempfile
import unittest
from pathlib import Path

from enterprise_data_agent.agent.memory import ConversationMemoryStore


class ConversationMemoryTests(unittest.TestCase):
    def test_memory_is_scoped_by_module_and_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ConversationMemoryStore(str(Path(tmp) / "memory.sqlite3"))
            store.append_turn(
                session_id="s1",
                module="mysql",
                question="Show project cost",
                answer="Total cost is 5000",
            )
            store.append_turn(
                session_id="s1",
                module="powerbi",
                question="Show KPI",
                answer="KPI is 10",
            )
            self.assertEqual(
                store.history(session_id="s1", module="mysql"),
                [("user", "Show project cost"), ("assistant", "Total cost is 5000")],
            )
            self.assertEqual(store.history(session_id="other", module="mysql"), [])

    def test_history_returns_at_least_previous_10_turns(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ConversationMemoryStore(str(Path(tmp) / "memory.sqlite3"))
            for index in range(12):
                store.append_turn(
                    session_id="s1",
                    module="sqlserver",
                    question=f"Question {index}",
                    answer=f"Answer {index}",
                )
            history = store.history(session_id="s1", module="sqlserver", limit=2)
            self.assertEqual(len(history), 20)
            self.assertEqual(history[0], ("user", "Question 2"))
            self.assertEqual(history[-1], ("assistant", "Answer 11"))

    def test_secrets_are_redacted_before_storage(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ConversationMemoryStore(str(Path(tmp) / "memory.sqlite3"))
            store.append_turn(
                session_id="s1",
                module="mysql",
                question="api_key=abc123 please remember table job_data",
                answer="I will use job_data",
            )
            history = store.history(session_id="s1", module="mysql")
            self.assertNotIn("abc123", history[0][1])
            self.assertIn("[REDACTED]", history[0][1])


if __name__ == "__main__":
    unittest.main()
