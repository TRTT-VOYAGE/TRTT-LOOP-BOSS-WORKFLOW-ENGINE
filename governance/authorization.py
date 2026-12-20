"""Reference validation for Owner-governed authorization records.

This module validates record shape and operation scope. It does not authenticate
the Owner, persist audit events, or enforce permissions in external systems.
"""

from __future__ import annotations

from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def validate_authorization_record(
    record: dict[str, Any], schema: dict[str, Any]
) -> list[str]:
    """Return validation errors; an empty list means the record passed checks."""
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: "
        f"{error.message}"
        for error in validator.iter_errors(record)
    ]
    if errors:
        return sorted(errors)

    decision = record["decision"]
    requested = set(record["requested_operations"])
    approved = set(decision["approved_operations"])

    if not approved.issubset(requested):
        extra = ", ".join(sorted(approved - requested))
        errors.append(
            "decision.approved_operations: contains operation(s) not requested: "
            f"{extra}"
        )

    if decision["status"] == "APPROVED" and not approved:
        errors.append(
            "decision.approved_operations: an approved decision must grant "
            "at least one requested operation"
        )

    return errors
