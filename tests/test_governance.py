import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from governance.authorization import validate_authorization_record

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class GovernanceAuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.schema = load_json("schemas/authorization.schema.json")
        self.example = load_json("examples/authorization.approved.example.json")

    def test_authorization_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.schema)

    def test_approved_example_passes_schema_and_semantic_validation(self):
        self.assertEqual(validate_authorization_record(self.example, self.schema), [])

    def test_non_owner_cannot_approve(self):
        record = json.loads(json.dumps(self.example))
        record["decision"]["decided_by"] = "DIAMOND KING ASSISTANT"
        self.assertTrue(validate_authorization_record(record, self.schema))

    def test_approval_cannot_grant_unrequested_operation(self):
        record = json.loads(json.dumps(self.example))
        record["decision"]["approved_operations"].append("MERGE")
        errors = validate_authorization_record(record, self.schema)
        self.assertTrue(any("not requested" in error for error in errors))

    def test_pending_record_cannot_grant_operations(self):
        record = json.loads(json.dumps(self.example))
        record["decision"] = {
            "status": "WAITING_FOR_OWNER",
            "approved_operations": ["WRITE_FILES"],
            "decided_by": None,
            "reference": None,
            "decided_at": None,
        }
        self.assertTrue(validate_authorization_record(record, self.schema))

    def test_denied_record_cannot_retain_granted_operations(self):
        record = json.loads(json.dumps(self.example))
        record["decision"].update({
            "status": "DENIED",
            "approved_operations": [],
            "reference": "EXAMPLE-DENIAL-REFERENCE",
        })
        self.assertEqual(validate_authorization_record(record, self.schema), [])

    def test_repository_scope_must_be_one_owner_repository(self):
        record = json.loads(json.dumps(self.example))
        record["repository_scope"] = "*"
        self.assertTrue(validate_authorization_record(record, self.schema))

    def test_unknown_fields_are_rejected(self):
        record = json.loads(json.dumps(self.example))
        record["access_token"] = "must-never-be-accepted"
        self.assertTrue(validate_authorization_record(record, self.schema))


if __name__ == "__main__":
    unittest.main()
