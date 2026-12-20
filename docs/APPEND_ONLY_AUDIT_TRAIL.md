# Append-only Audit Trail Contract

**Status:** Version 1 event contract and local validation tests  
**Human Owner:** ABU TAHER  
**Coordinating assistant identity:** DIAMOND KING ASSISTANT

## Repository identity

| Field | Definition |
|---|---|
| Repo Name | TRTT-LOOP-BOSS-WORKFLOW-ENGINE |
| Job | Define a consistent, hash-linked record for governance and workflow events. |
| Connects To | The local Owner Authorization and Approval Gate contracts in this repository; no live storage integration is asserted. |
| Input | A sanitized event envelope, action context, optional authorization reference, and evidence references. |
| Output | A schema-valid event record with sequence and hash-chain fields. |
| Rule | Append new events; never rewrite or silently remove historical events. |

## Event envelope

The version 1 contract is defined in `schemas/audit-event.schema.json`. Every event carries:

- A UUID event ID and a positive, stream-local sequence number.
- An event type, occurrence time, recording time, actor type/ID, task ID, repository scope, operation, and outcome.
- An optional authorization ID and up to 20 unique evidence URIs.
- A SHA-256 digest for any separately retained event data; raw payloads are intentionally not part of this public contract.
- The previous event hash and current event hash.

The genesis event uses sequence `1` and a null previous hash. Later events require a 64-character lowercase hexadecimal previous hash. Sequence continuity, uniqueness, and hash correctness across a complete stream require validation by a consumer; JSON Schema alone cannot establish them.

## Canonical hash procedure

For version 1, calculate `event_hash` as follows:

1. Build the event object with all required fields except `event_hash`.
2. Serialize that object as UTF-8 JSON with object keys sorted lexicographically, separators `,` and `:` (no extra whitespace), and non-ASCII characters preserved.
3. Compute SHA-256 over those serialized bytes and encode the digest as 64 lowercase hexadecimal characters.
4. For the next event, set `previous_event_hash` to the prior event's calculated `event_hash`.

The `data_digest` is the SHA-256 digest of separately retained, sanitized event data. If no separate data is retained, use the SHA-256 digest of the empty byte string. Do not place credentials, access tokens, secrets, private content, or sensitive personal information in summaries, evidence references, or external payloads.

## Append-only and verification requirements

A conforming future storage adapter should:

- Create events only; provide no ordinary update or delete operation for historical events.
- Enforce one monotonically increasing sequence per audit stream and reject gaps or duplicate event IDs.
- Verify each event hash and its previous-hash link before accepting an append.
- Restrict write access and retain independently protected checkpoints of the latest sequence and hash.
- Record corrections as new compensating events rather than editing history.
- Export enough evidence to independently re-verify a stream.

A hash chain is tamper-evident only when a trusted checkpoint or copy of the chain head is protected separately. A chain by itself does not prevent truncation, deletion, replacement, or a privileged actor from rebuilding the chain.

## Result and evidence labels

Use the repository evidence vocabulary: `PASS`, `FAIL`, `NOT TESTED`, `NOT VERIFIED`, `BLOCKED`, `TODO`, and `WAITING FOR OWNER`. A schema-valid record is not proof that it was durably stored or that an event actually occurred.

## Explicit non-goals

This PR adds a contract, documentation, a sanitized illustrative event, and automated local tests only. It does not create a database, immutable object store, append API, signing service, key management, identity verification, access-control policy, retention system, event exporter, or live GitHub integration. No runtime enforcement or production audit trail is claimed.
