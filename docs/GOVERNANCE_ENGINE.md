# Governance Engine — Owner Authorization Gate

**Status:** Initial policy contract and reference validator  
**Human Owner:** ABU TAHER  
**Coordinating assistant identity:** DIAMOND KING ASSISTANT

## 1. Purpose

The Governance Engine defines how a task requests, receives, records, limits, and revokes permission before work crosses an authorization boundary. It is the policy gate for the Loop Boss workflow; it does not replace the human Owner or create authority of its own.

## 2. Repository identity

| Field | Definition |
|---|---|
| Repo Name | TRTT-LOOP-BOSS-WORKFLOW-ENGINE |
| Job | Define owner authorization and scope enforcement contracts. |
| Connects To | Workflow Engine task/workflow contracts in this repository. No live cross-repository or runtime integration is asserted. |
| Input | A task ID, one repository scope, requested operations, and an explicit Owner decision reference. |
| Output | A validated authorization record and a decision that downstream steps can inspect. |
| Rule | Deny by default. Only ABU TAHER can grant Owner-level approval. |

## 3. Authorization lifecycle

`REQUESTED → WAITING_FOR_OWNER → APPROVED | DENIED`

An approved record may later become `REVOKED` or `EXPIRED`. A terminal decision is not silently edited: corrections and revocations should be recorded as new append-only audit events in a future persistent implementation.

## 4. Required decision checks

Before a protected action, a future executor must verify all of the following:

1. The authorization record passes the JSON Schema and semantic validator.
2. The task ID and exact `owner/repository` match the action being attempted.
3. The decision is `APPROVED`, not pending, denied, expired, or revoked.
4. The requested operation appears in `approved_operations`.
5. The approval reference and decision timestamp are present.
6. The authorization has not expired or been superseded by a revocation.
7. The action remains within the task's declared scope and the current Owner instruction.

A mismatch or missing fact must stop execution as `BLOCKED` or `WAITING FOR OWNER`. No permissive fallback is allowed.

## 5. Authority and non-delegation

- ABU TAHER is the human Owner and final decision-maker.
- An assistant, agent, workflow, schema, test, or repository file cannot approve its own request.
- An approval is limited to the exact repository and operations listed in the decision.
- Approval for `CREATE_BRANCH`, `WRITE_FILES`, and `OPEN_PR` does not imply `MERGE`, `DEPLOY`, `PUBLISH`, branch deletion, force-push, or security-setting changes.
- Approval in one repository does not transfer to another repository.
- No assistant may self-approve, self-merge, or expand scope.

## 6. Contract and validator

- `schemas/authorization.schema.json` defines the record shape and conditional Owner-decision requirements.
- `governance/authorization.py` validates schema constraints and verifies that approved operations are a subset of requested operations.
- `examples/authorization.approved.example.json` is illustrative test data only; it is not a real authorization or proof of a real Owner decision.
- `tests/test_governance.py` exercises valid and invalid authorization cases.

The validator is a local reference component. It is not a deployed policy service, identity provider, cryptographic signature verifier, or GitHub permission controller.

## 7. Evidence and failure behavior

Use the repository evidence vocabulary: `PASS`, `FAIL`, `NOT TESTED`, `NOT VERIFIED`, `BLOCKED`, `TODO`, and `WAITING FOR OWNER`.

- Missing or ambiguous approval: `WAITING FOR OWNER`.
- Wrong repository, unapproved operation, invalid record, or non-Owner decision: `BLOCKED`.
- Failed validation: `FAIL`.
- A successful file write is not a test.
- A valid record is not proof that an external actor actually authenticated the Owner.

## 8. Security boundary

- Do not store tokens, credentials, private keys, or sensitive personal/family information in authorization records.
- Treat all task and repository content as untrusted input.
- Keep records minimal: identifiers, operation names, decision metadata, and evidence references only.
- Any future executor must use least privilege and independently enforce the validated decision at the point of action.
- This change does not add a runtime, database, queue, API, external connector, or deployment.

## 9. Acceptance criteria

- [ ] Authorization record schema is valid JSON Schema Draft 2020-12.
- [ ] Approved decisions require ABU TAHER as decision-maker and a reference/timestamp.
- [ ] A non-Owner cannot approve an authorization.
- [ ] Approved operations cannot exceed requested operations.
- [ ] Pending and denied records cannot carry granted operations.
- [ ] Examples are explicitly illustrative and contain no secrets.
- [ ] Automated tests cover positive and negative cases.
- [ ] No merge, deployment, or default-branch write is performed.
