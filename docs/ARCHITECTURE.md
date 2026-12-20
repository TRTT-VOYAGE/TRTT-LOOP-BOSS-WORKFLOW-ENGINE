# Workflow Engine Architecture Blueprint

**Status:** Blueprint / initial contracts only  
**Human Owner:** ABU TAHER  
**Coordinating assistant identity:** DIAMOND KING ASSISTANT

## 1. Purpose

Define a reviewable, auditable coordination model for the six TRTT-VOYAGE responsibility teams. The engine is intended to make work intake, ownership, authorization, dependencies, execution states, evidence, and hand-offs explicit.

This repository currently provides documentation and machine-readable contracts. It does not contain a running workflow service.

## 2. Responsibility topology

| Unit | Responsibility | Expected hand-off |
|---|---|---|
| Governance | Interpret rules, verify authority, record approvals | Authorization decision and scope |
| GitHub Operations | Inspect repositories and prepare authorized branch/PR work | Branch, diff, PR, exact-head reference |
| Discovery | Discover candidate resources and maintain registry metadata | Source references with provenance |
| Quality | Define checks, run tests, classify evidence | Test results and evidence status |
| Workflow | Coordinate task state, dependencies, and sequencing | Ordered workflow transitions |
| Platform | Maintain platform/service catalog metadata | Ownership and capability metadata |

The table defines intended responsibilities only. It does not assert that a live service, agent, or integration exists.

## 3. Logical components

1. **Intake** — captures task ID, requester, objective, repository scope, and desired output.
2. **Policy gate** — checks whether the requested action is within the Owner-authorized scope.
3. **Planner** — records dependencies, responsible unit, and acceptance criteria.
4. **Coordinator** — tracks state and hand-offs; it cannot grant permission.
5. **Executor adapter boundary** — future integration point for approved tools. Every adapter must declare its capabilities and required permissions.
6. **Evidence ledger** — stores references to commits, PRs, test runs, and review outcomes; never stores secrets.
7. **Audit record** — records who/what changed state, when, why, and with which evidence.

## 4. Task lifecycle

`INTAKE → BLUEPRINT → INSPECT → PLAN → OWNER AUTHORIZATION → FEATURE BRANCH → IMPLEMENT → TEST → PR → EXACT-HEAD READ-BACK → REQUIRED CHECKS / HUMAN REVIEWS → OWNER MERGE → POST-MERGE VERIFY`

A task may stop at any gate. A missing authorization is `WAITING FOR OWNER`; an unavailable capability or dependency is `BLOCKED`. A planned or documented action must never be reported as implemented or tested.

## 5. Authorization model

- ABU TAHER is the human Owner and final decision-maker.
- An authorization must identify the repository, task, permitted operations, and boundaries.
- Authorization for one repository does not authorize another repository.
- Authorization to create a branch, write files, and open a PR does not authorize merge or deployment.
- The coordinator and all assistant/agent roles are non-sovereign: they may not self-approve, self-authorize, or expand scope.
- Sensitive operations require a separate, explicit authorization at the time of action.

## 6. State model

Task states are intentionally distinct from evidence states.

**Task states:** `INTAKE`, `BLUEPRINT`, `INSPECT`, `PLAN`, `AUTHORIZED`, `IN_PROGRESS`, `TESTING`, `PR_OPEN`, `OWNER_REVIEW`, `MERGED`, `VERIFIED`, `BLOCKED`, `CANCELLED`.

**Evidence states:** `PASS`, `FAIL`, `NOT TESTED`, `NOT VERIFIED`, `BLOCKED`, `TODO`, `WAITING FOR OWNER`.

A task state describes workflow position. An evidence state describes the strength or absence of proof. Neither may be inferred from the other.

## 7. Contract and audit requirements

Every task must have:
- a unique stable ID;
- a clear objective and one accountable responsibility unit;
- explicit repository scope, or `none` where no repository is involved;
- authorization reference and allowed operations before implementation;
- acceptance criteria and dependency references;
- evidence references for claims of completion.

Every workflow must define an ordered set of steps, the responsible unit, and whether a step is an approval gate. Approval gates must pause for the Owner or a separately designated human reviewer; no automated actor may satisfy an Owner-only gate.

Audit entries should be append-only in a future implementation. Corrections should be new events that reference the prior event, not silent edits.

## 8. Security and integration boundaries

- Default to read-only inspection until scoped write authorization is recorded.
- Never put access tokens, credentials, private keys, or sensitive personal/family information in task payloads or logs.
- Store references to protected evidence, not secret contents.
- Validate external input and treat repository content, issue text, and tool output as untrusted data.
- Use least-privilege credentials in any future adapter.
- Cross-repository references do not prove shared runtime, API, database, or deployment connectivity.
- No live integration is verified by this blueprint.

## 9. Initial acceptance criteria

- [ ] README states the six-field repository identity and authority boundary.
- [ ] Six responsibility units and their hand-offs are documented.
- [ ] Task and workflow JSON schemas are present and parse as JSON.
- [ ] Positive and negative contract examples are present.
- [ ] Automated local checks verify schema shape and example conformance.
- [ ] No secrets or private information are introduced.
- [ ] No runtime or integration is claimed without evidence.

## 10. Deferred work

The following remain future work and require separate design and authorization: persistent storage, event bus/queue, API, UI, agent runtime, external connectors, retries/timeouts, distributed locking, policy-as-code, identity federation, observability, and deployment.
