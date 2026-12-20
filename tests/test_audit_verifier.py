import copy
import json
import tempfile
import unittest
from pathlib import Path

from governance.audit_verifier import calculate_event_hash, load_jsonl, verify_events

ROOT = Path(__file__).resolve().parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def make_second_event(first):
    second = copy.deepcopy(first)
    second["event_id"] = "f31f2a0a-5c0d-4c0a-8a5f-3b4e4f8d3c21"
    second["sequence"] = 2
    second["occurred_at"] = "2026-12-20T12:05:00Z"
    second["recorded_at"] = "2026-12-20T12:05:01Z"
    second["previous_event_hash"] = first["event_hash"]
    second["event_hash"] = calculate_event_hash(second)
    return second


class AuditVerifierTests(unittest.TestCase):
    def setUp(self):
        self.schema = load_json("schemas/audit-event.schema.json")
        self.first = load_json("examples/audit-event.example.json")
        self.second = make_second_event(self.first)

    def test_valid_single_event_passes(self):
        self.assertEqual(verify_events([self.first], self.schema), [])

    def test_valid_two_event_chain_passes(self):
        self.assertEqual(verify_events([self.first, self.second], self.schema), [])

    def test_mutated_event_hash_fails(self):
        event = copy.deepcopy(self.first)
        event["outcome"] = "BLOCKED"
        self.assertTrue(any("event_hash mismatch" in e for e in verify_events([event], self.schema)))

    def test_broken_previous_hash_fails(self):
        event = copy.deepcopy(self.second)
        event["previous_event_hash"] = "a" * 64
        event["event_hash"] = calculate_event_hash(event)
        self.assertTrue(any("previous_event_hash" in e for e in verify_events([self.first, event], self.schema)))

    def test_sequence_gap_fails(self):
        event = copy.deepcopy(self.second)
        event["sequence"] = 3
        event["event_hash"] = calculate_event_hash(event)
        self.assertTrue(any("sequence must be 2" in e for e in verify_events([self.first, event], self.schema)))

    def test_duplicate_event_id_fails(self):
        event = copy.deepcopy(self.second)
        event["event_id"] = self.first["event_id"]
        event["event_hash"] = calculate_event_hash(event)
        self.assertTrue(any("duplicate event_id" in e for e in verify_events([self.first, event], self.schema)))

    def test_schema_violation_fails(self):
        event = copy.deepcopy(self.first)
        event["unexpected"] = True
        event["event_hash"] = calculate_event_hash(event)
        self.assertTrue(any("schema" in e for e in verify_events([event], self.schema)))

    def test_jsonl_loader_reads_events(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text(json.dumps(self.first) + "\n" + json.dumps(self.second) + "\n", encoding="utf-8")
            self.assertEqual(load_jsonl(path), [self.first, self.second])


if __name__ == "__main__":
    unittest.main()
