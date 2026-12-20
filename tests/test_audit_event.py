import copy
import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def canonical_event_bytes(event: dict) -> bytes:
    """Version 1 canonical JSON: sorted keys, compact separators, UTF-8."""
    unsigned = {key: value for key, value in event.items() if key != "event_hash"}
    return json.dumps(
        unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def calculate_event_hash(event: dict) -> str:
    return hashlib.sha256(canonical_event_bytes(event)).hexdigest()


class AuditEventContractTests(unittest.TestCase):
    def setUp(self):
        self.schema = load_json("schemas/audit-event.schema.json")
        self.example = load_json("examples/audit-event.example.json")
        self.validator = Draft202012Validator(
            self.schema, format_checker=FormatChecker()
        )

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.schema)

    def test_example_passes_schema_and_hash_verification(self):
        self.assertEqual(list(self.validator.iter_errors(self.example)), [])
        self.assertEqual(self.example["event_hash"], calculate_event_hash(self.example))

    def test_unknown_fields_are_rejected(self):
        event = copy.deepcopy(self.example)
        event["access_token"] = "must-not-be-recorded"
        self.assertTrue(list(self.validator.iter_errors(event)))

    def test_genesis_event_requires_null_previous_hash(self):
        event = copy.deepcopy(self.example)
        event["previous_event_hash"] = "a" * 64
        self.assertTrue(list(self.validator.iter_errors(event)))

    def test_non_genesis_event_requires_previous_hash(self):
        event = copy.deepcopy(self.example)
        event["sequence"] = 2
        event["previous_event_hash"] = None
        self.assertTrue(list(self.validator.iter_errors(event)))

    def test_hash_chain_links_second_event_to_first(self):
        first = copy.deepcopy(self.example)
        second = copy.deepcopy(first)
        second["event_id"] = "f31f2a0a-5c0d-4c0a-8a5f-3b4e4f8d3c21"
        second["sequence"] = 2
        second["occurred_at"] = "2026-12-20T12:05:00Z"
        second["recorded_at"] = "2026-12-20T12:05:01Z"
        second["previous_event_hash"] = calculate_event_hash(first)
        second["event_hash"] = calculate_event_hash(second)
        self.assertEqual(list(self.validator.iter_errors(second)), [])
        self.assertEqual(second["previous_event_hash"], first["event_hash"])
        self.assertEqual(second["event_hash"], calculate_event_hash(second))

    def test_event_mutation_invalidates_existing_hash(self):
        event = copy.deepcopy(self.example)
        event["outcome"] = "BLOCKED"
        self.assertNotEqual(event["event_hash"], calculate_event_hash(event))

    def test_digest_must_be_lowercase_sha256_hex(self):
        event = copy.deepcopy(self.example)
        event["data_digest"] = "NOT-A-DIGEST"
        self.assertTrue(list(self.validator.iter_errors(event)))

    def test_actor_and_operation_are_constrained(self):
        event = copy.deepcopy(self.example)
        event["actor"]["type"] = "UNKNOWN"
        event["operation"] = "UNRECOGNIZED"
        self.assertTrue(list(self.validator.iter_errors(event)))


if __name__ == "__main__":
    unittest.main()
