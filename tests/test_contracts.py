import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class ContractSchemaTests(unittest.TestCase):
    def setUp(self):
        self.task_schema = load_json("schemas/task.schema.json")
        self.workflow_schema = load_json("schemas/workflow.schema.json")

    def test_schemas_are_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.task_schema)
        Draft202012Validator.check_schema(self.workflow_schema)

    def test_task_example_is_valid(self):
        Draft202012Validator(self.task_schema).validate(
            load_json("examples/task.example.json")
        )

    def test_workflow_example_is_valid(self):
        Draft202012Validator(self.workflow_schema).validate(
            load_json("examples/workflow.example.json")
        )

    def test_task_rejects_missing_authorization(self):
        task = load_json("examples/task.example.json")
        del task["authorization"]
        errors = list(Draft202012Validator(self.task_schema).iter_errors(task))
        self.assertTrue(errors, "Task without authorization must be rejected")

    def test_workflow_rejects_approval_gate_without_human_authority(self):
        workflow = load_json("examples/workflow.example.json")
        gated_step = workflow["steps"][1]
        gated_step["approval_authority"] = "NONE"
        errors = list(Draft202012Validator(self.workflow_schema).iter_errors(workflow))
        self.assertTrue(errors, "Approval gate without human authority must be rejected")


if __name__ == "__main__":
    unittest.main()
