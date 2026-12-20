import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from governance.approval_gate import evaluate_authorization

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


def load_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class OwnerApprovalGateTests(unittest.TestCase):
    def setUp(self):
        self.schema = load_json("schemas/authorization.schema.json")
        self.record = load_json("examples/authorization.approved.example.json")
        self.context = {
            "task_id": self.record["task_id"],
            "repository_scope": self.record["repository_scope"],
            "operation": "WRITE_FILES",
            "schema": self.schema,
            "now": NOW,
        }

    def evaluate(self, record=None, **overrides):
        context = {**self.context, **overrides}
        return evaluate_authorization(record or self.record, **context)

    def test_exact_owner_approved_scope_is_allowed(self):
        self.assertEqual(self.evaluate()["status"], "ALLOW")

    def test_wrong_task_is_blocked(self):
        result = self.evaluate(task_id="TRTT-OTHER-TASK")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("Task ID", result["reason"])

    def test_wrong_repository_is_blocked(self):
        result = self.evaluate(repository_scope="TRTT-VOYAGE/OTHER-REPO")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("Repository", result["reason"])

    def test_unapproved_operation_is_blocked(self):
        result = self.evaluate(operation="MERGE")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("not explicitly approved", result["reason"])

    def test_waiting_for_owner_does_not_pass(self):
        record = json.loads(json.dumps(self.record))
        record["decision"] = {
            "status": "WAITING_FOR_OWNER",
            "approved_operations": [],
            "decided_by": None,
            "reference": None,
            "decided_at": None,
        }
        self.assertEqual(self.evaluate(record)["status"], "WAITING_FOR_OWNER")

    def test_denied_expired_and_revoked_decisions_are_blocked(self):
        for status in ("DENIED", "EXPIRED", "REVOKED"):
            with self.subTest(status=status):
                record = json.loads(json.dumps(self.record))
                record["decision"].update({
                    "status": status,
                    "approved_operations": [],
                    "reference": f"EXAMPLE-{status}",
                })
                self.assertEqual(self.evaluate(record)["status"], "BLOCKED")

    def test_future_decision_timestamp_is_blocked(self):
        record = json.loads(json.dumps(self.record))
        record["decision"]["decided_at"] = "2026-12-21T00:00:00Z"
        self.assertEqual(self.evaluate(record)["status"], "BLOCKED")

    def test_naive_evaluation_time_is_blocked(self):
        result = self.evaluate(now=datetime(2026, 12, 20, 12, 0))
        self.assertEqual(result["status"], "BLOCKED")

    def test_invalid_record_is_blocked(self):
        record = json.loads(json.dumps(self.record))
        record["decision"]["decided_by"] = "DIAMOND KING ASSISTANT"
        self.assertEqual(self.evaluate(record)["status"], "BLOCKED")

    def test_empty_action_context_is_blocked(self):
        self.assertEqual(self.evaluate(operation="")["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
