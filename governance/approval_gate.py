"""Deterministic local gate for scoped Owner authorization records.

This evaluator is a reference policy component. It does not authenticate a
human, call GitHub, persist audit events, or enforce permissions in external
systems. The caller must supply the exact action context at the point of use.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from governance.authorization import validate_authorization_record


def evaluate_authorization(
    record: dict[str, Any],
    *,
    task_id: str,
    repository_scope: str,
    operation: str,
    schema: dict[str, Any],
    now: datetime | None = None,
) -> dict[str, str]:
    """Return ALLOW only for an exact, schema-valid, Owner-approved scope."""
    def blocked(reason: str) -> dict[str, str]:
        return {"status": "BLOCKED", "reason": reason}

    if not isinstance(record, dict):
        return blocked("Authorization record must be an object.")
    if not all(isinstance(value, str) and value.strip() for value in
               (task_id, repository_scope, operation)):
        return blocked("Task, repository, and operation context must be non-empty strings.")

    errors = validate_authorization_record(record, schema)
    if errors:
        return blocked("Authorization record failed validation: " + "; ".join(errors))

    if record["task_id"] != task_id:
        return blocked("Task ID does not match the authorization scope.")
    if record["repository_scope"] != repository_scope:
        return blocked("Repository scope does not match the authorization scope.")

    decision = record["decision"]
    status = decision["status"]
    if status == "WAITING_FOR_OWNER":
        return {"status": "WAITING_FOR_OWNER", "reason": "Explicit Owner decision is still required."}
    if status != "APPROVED":
        return blocked(f"Authorization decision is {status}; only APPROVED may pass.")

    if record["owner"] != "ABU TAHER" or decision["decided_by"] != "ABU TAHER":
        return blocked("Owner-level approval must be recorded as decided by ABU TAHER.")
    if operation not in decision["approved_operations"]:
        return blocked("Requested operation is not explicitly approved.")

    decided_at = datetime.fromisoformat(decision["decided_at"].replace("Z", "+00:00"))
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None or current_time.utcoffset() is None:
        return blocked("Evaluation time must include a timezone.")
    if decided_at > current_time:
        return blocked("Approval decision timestamp is in the future.")

    return {"status": "ALLOW", "reason": "Exact task, repository, operation, and Owner approval checks passed."}
