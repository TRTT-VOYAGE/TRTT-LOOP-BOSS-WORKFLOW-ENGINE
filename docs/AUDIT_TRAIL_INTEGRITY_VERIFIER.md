# Audit Trail Integrity Verifier

**Status:** Local offline reference implementation  
**Human Owner:** ABU TAHER  
**Coordinating assistant identity:** DIAMOND KING ASSISTANT

## Repository identity

| Field | Definition |
|---|---|
| Repo Name | TRTT-LOOP-BOSS-WORKFLOW-ENGINE |
| Job | Independently check a supplied audit JSONL stream against the v1 event schema and hash-chain convention. |
| Connects To | The local audit event schema and append-only audit contract in this repository; no live storage connection is asserted. |
| Input | A UTF-8 JSON Lines file containing one audit event object per non-empty line. |
| Output | PASS or FAIL diagnostics for schema, event hash, sequence, duplicate IDs, and previous-hash continuity. |
| Rule | Verify supplied bytes and records only; never claim identity, truth, immutability, or durable retention. |

## Run

From the repository root:

```bash
python -m governance.audit_verifier path/to/events.jsonl
```

Optionally supply a schema file:

```bash
python -m governance.audit_verifier path/to/events.jsonl --schema schemas/audit-event.schema.json
```

The JSONL stream must begin at sequence 1. Each following event must increment the sequence by one and point to the calculated hash of the immediately preceding event. Blank lines are ignored.

## Checks

- JSON Schema Draft 2020-12 validation, including declared formats.
- Canonical SHA-256 event hash using sorted keys, compact JSON separators, UTF-8, and omission of `event_hash` during calculation.
- Genesis and subsequent previous-hash linkage.
- Contiguous sequence numbers starting at one.
- Duplicate event ID detection.
- Malformed JSON and file/schema read errors.

Exit codes: `0` = local checks PASS; `1` = stream verification FAIL; `2` = input/schema read or JSON parsing error.

## Evidence boundary

A PASS means only that the supplied stream is internally consistent under this local contract. It does not authenticate actors, prove that events occurred, prevent truncation or complete-chain replacement, establish a trusted checkpoint, or prove secure storage/retention. A separately protected checkpoint or independently retained chain head is still required to detect replacement or truncation.

This is an offline reference utility. It does not write, append, update, delete, sign, transmit, or persist audit events. No production database, API, immutable storage, key management, identity provider, or live GitHub integration is implemented.
