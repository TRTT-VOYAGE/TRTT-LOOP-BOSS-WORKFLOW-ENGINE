# Owner Approval Gate

**Status:** Local reference evaluator and automated tests  
**Human Owner:** ABU TAHER  
**Coordinating assistant identity:** DIAMOND KING ASSISTANT

## Purpose

The Owner Approval Gate is the point-of-action check between a recorded authorization request and a proposed protected operation. It evaluates the authorization record against the exact task, repository, operation, and decision context supplied by the caller.

## Repository identity

| Field | Definition |
|---|---|
| Repo Name | TRTT-LOOP-BOSS-WORKFLOW-ENGINE |
| Job | Evaluate whether a specific action is inside an explicit Owner-approved authorization. |
| Connects To | Governance Engine authorization schema and validator in this repository; no live external integration is asserted. |
| Input | Authorization record, exact task ID, exact owner/repository, operation name, and timezone-aware evaluation time. |
| Output | ALLOW, BLOCKED, or WAITING_FOR_OWNER with a human-readable reason. |
| Rule | Deny by default; only ABU TAHER may grant Owner-level approval. |

## Evaluation sequence

1. Validate the record against schemas/authorization.schema.json and the semantic validator.
2. Require exact task ID equality.
3. Require exact owner/repository equality.
4. Return WAITING_FOR_OWNER for a pending decision.
5. Require decision status APPROVED; DENIED, EXPIRED, and REVOKED are blocked.
6. Require Owner identity and decision-maker to be ABU TAHER.
7. Require the exact requested operation to appear in approved_operations.
8. Reject a future decision timestamp and a timezone-naive evaluation timestamp.
9. Return ALLOW only after every check passes.

Any missing, malformed, mismatched, or unapproved fact fails closed. ALLOW means only that this local evaluator accepted the supplied record and context; it is not an authenticated identity assertion or external permission grant.

## Result contract

- ALLOW: all local policy checks passed for this exact action context.
- BLOCKED: the record is invalid, mismatched, denied, expired, revoked, or does not authorize the operation.
- WAITING_FOR_OWNER: no final Owner decision has been recorded.

## Explicit non-goals

This implementation does not authenticate the Owner, verify cryptographic signatures, maintain a revocation database, persist append-only audit events, call GitHub, control credentials, intercept tool calls, or enforce permissions in an external runtime. The caller must invoke the evaluator immediately before the action and must not treat a prior ALLOW result as reusable for a different action.

No merge, deployment, branch deletion, force-push, publication, or security-setting change is authorized by this component. Those operations require their own explicit Owner authorization.

## Verification

tests/test_approval_gate.py covers exact-scope allow, task/repository mismatch, unapproved operation, pending/denied/expired/revoked decisions, future decision time, timezone handling, malformed records, and empty action context.

The approved JSON example remains illustrative test data only. It is not a real Owner approval.
