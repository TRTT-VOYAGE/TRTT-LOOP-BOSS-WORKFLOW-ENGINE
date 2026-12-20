"""Verify a JSONL audit stream against the v1 schema and SHA-256 chain contract.

This is an offline verifier. It does not authenticate actors, prove event occurrence,
or protect a chain head from replacement or truncation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator, FormatChecker


def canonical_event_bytes(event: dict[str, Any]) -> bytes:
    """Return v1 canonical JSON bytes, excluding the event_hash field."""
    unsigned = {key: value for key, value in event.items() if key != "event_hash"}
    return json.dumps(
        unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def calculate_event_hash(event: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_event_bytes(event)).hexdigest()


def verify_events(
    events: Iterable[dict[str, Any]], schema: dict[str, Any]
) -> list[str]:
    """Return all detectable stream errors; an empty list means local checks pass."""
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors: list[str] = []
    seen_ids: set[str] = set()
    previous_hash: str | None = None

    for line_number, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            errors.append(f"line {line_number}: event must be a JSON object")
            continue

        for issue in validator.iter_errors(event):
            location = ".".join(str(part) for part in issue.absolute_path) or "$"
            errors.append(f"line {line_number}: schema {location}: {issue.message}")

        event_id = event.get("event_id")
        if isinstance(event_id, str):
            if event_id in seen_ids:
                errors.append(f"line {line_number}: duplicate event_id {event_id}")
            seen_ids.add(event_id)

        expected_sequence = line_number
        if event.get("sequence") != expected_sequence:
            errors.append(
                f"line {line_number}: sequence must be {expected_sequence}, "
                f"got {event.get('sequence')!r}"
            )

        expected_previous = previous_hash
        if event.get("previous_event_hash") != expected_previous:
            errors.append(
                f"line {line_number}: previous_event_hash does not match "
                "the preceding event (genesis must be null)"
            )

        supplied_hash = event.get("event_hash")
        calculated_hash = calculate_event_hash(event)
        if supplied_hash != calculated_hash:
            errors.append(f"line {line_number}: event_hash mismatch")

        # Continue from the calculated hash so later links are checked against
        # the actual preceding event content, even if its supplied hash is bad.
        previous_hash = calculated_hash

    if not errors and line_number_if_empty(events) == 0:
        errors.append("stream is empty")
    return errors


def line_number_if_empty(events: Iterable[dict[str, Any]]) -> int:
    """Compatibility helper for callers passing a sized collection."""
    try:
        return len(events)  # type: ignore[arg-type]
    except TypeError:
        return -1


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    events = []
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw_line.strip():
            continue
        try:
            events.append(json.loads(raw_line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"line {line_number}: invalid JSON: {exc.msg}") from exc
    return events


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify a TRTT audit JSONL stream.")
    parser.add_argument("stream", type=Path, help="UTF-8 JSON Lines audit stream")
    parser.add_argument(
        "--schema",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "schemas" / "audit-event.schema.json",
        help="audit event JSON Schema (default: repository v1 schema)",
    )
    args = parser.parse_args(argv)

    try:
        events = load_jsonl(args.stream)
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2

    errors = verify_events(events, schema)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"PASS: verified {len(events)} audit event(s); hash chain is internally consistent.")
    print("NOT VERIFIED: actor identity, event truth, trusted checkpoint, and external retention.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
