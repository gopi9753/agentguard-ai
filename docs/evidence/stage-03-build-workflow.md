# AG-BUILD-005 — Database-independent support workflow

## Objective and baseline

The maintainer authorized the pre-dispatch `support.ticket.v1` workflow and its Python request/result contracts in Stage 03 — Build. The task covered offline orchestration, typed failure outcomes, focused tests and traceability. Local Windows and Python 3.12.10 were verified. The selected model, reasoning effort and desktop approval setting for this task are **NOT VERIFIED**. Additional financial expenditure was INR 0.

The repository root matched the task workspace. The worktree was clean on `main` at `fa374ce`, one commit ahead of the local `origin/main` tracking ref, with 69 committed files. The baseline unit suite passed all 55 tests in 0.030 s. Both protected checksums matched before implementation.

## Contracts and integration

1. `SupportWorkflow.run` accepts the existing validated `SupportRequest`, a server-supplied `OperationContext` containing the operation and requester, and the existing `ProviderBudget`. The request ticket must match the resolved operation ticket. The context ties the requester's role, principal and tenant to the operation namespace and reuses the assigned executor in `OperationRef`.
2. `EvidenceRetriever.search` receives an `EvidenceQuery` with the exact request, operation context and remaining elapsed allowance. `EvidenceBatch` identifies that query and carries an ordered tuple of tenant-qualified `SourceUnit` values. A wrong query, invalid batch or foreign unit fails closed before the provider. `ModelInput` applies the existing size and unique chunk constraints. The model receives the request, evidence and budget without requester, policy or permission facts.
3. The existing `generate_response` validates the candidate type, cited references, target ticket and usage against the invocation and budget. The answer candidate preserves every offered reference in order for later provenance checks. `NoAction` covers both a cited answer without a proposal and `insufficient_evidence`, with `no_action_proposed` as the run reason. Answer data is internal until a scoped result projector is available.
4. A validated acknowledgment proposal becomes an `ActionBinding` for the supplied operation and ticket. `AuthorityResolver.resolve` supplies independent policy and authority for that binding. The existing pure `Policy.evaluate` denies absent, invalid or mismatched authority. Denial returns `Rejected` with `rejected_before_execution`. `ApprovalRequired` preserves the exact approval binding and versioned decision. `EligibleExecution` preserves the exact action and policy version for a future guarded recheck. Eligibility is a pre-dispatch classification.
5. `WorkflowFailure` preserves safe provider failure codes and classifies invalid input/context, retrieval failure, invalid evidence and elapsed deadline. Exceptions at injected ports map to safe dependency failures or an authority denial, with raw messages omitted. Zero step, usage or time budget stops before retrieval. Retrieval reduces the provider's remaining time in whole milliseconds rounded down. A monotonic elapsed limit drops late provider and authority results at or beyond the deadline. Synchronous calls can continue until they return, so observation supplies no cancellation or trusted UTC deadline evidence.

The workflow uses synchronous ports for this offline component slice. It reuses the provider's synthetic evidence rubric and checks citations against the supplied units. Semantic support from other providers requires separate evaluation. The workflow contains no executor, approval service, audit writer, server or database adapter. `ticket.escalate@1` remains unavailable pending approval of its parameter schema and queue allowlist. [API schemas](../design/03-api-and-identity-contracts.md#schemas-and-synthetic-examples) · [Runtime and provenance](../design/04-agent-rag-mcp-design.md#runtime) · [Authorization ordering](../design/05-security-and-threat-model.md#ag-r01-authorization-ordering)

## Component test mapping

All entries below are partial unit-level evidence from assembling the real workflow, provider boundary and policy with synthetic port responses. All 35 acceptance tests remain **NOT RUN**.

| Requirement and planned check | Workflow unit evidence | Pending verification |
| --- | --- | --- |
| FR-002 · AC-002/T-002 | Existing v1 field decoding, typed no-action result, invalid request and wrong operation ticket | HTTP schemas, status and authorized result projection |
| FR-003 · AC-003/T-003 | Repeatable handoffs, malformed payload rejection, strict context and typed provider failures | Asynchronous runtime and persisted checkpoint behavior |
| FR-004 · AC-004/T-004 | Cited answer, explicit gap, exact reference membership, all-unit dependencies, mixed-tenant and mismatched-query rejection | Effective search authorization, same-tenant revocation and historical withholding |
| FR-005 · AC-005/T-005 | Wrong ticket, unknown tool, unsupported version and escalation rejected before the policy resolver | Registered simulator, guarded dispatch and result validation |
| FR-006, NFR-002 · AC-006/T-006, AC-026/T-026 | Explicit allow, deny and require-approval, missing or inconsistent authority, ignored raw authorization claims, read-port spies | Fresh authority ordering, actual capability enforcement and zero forbidden durable effects |
| FR-007 · AC-007/T-007 | Approval binding preserves exact operation, ticket, tool version and policy version without a handoff | Separate authorized approver, expiry, revocation and atomic consumption |
| FR-008 · AC-008/T-008 | Rejected-before-execution outcome and exact eligible handoff, with no attempt or receipt | Admission, durable idempotency, all execution outcomes and reconciliation |
| NFR-001 · AC-025/T-025 | Structural cross-tenant context and evidence rejection | Effective database authorization, privileges and row-level isolation |
| NFR-004 · AC-028/T-028 | Empty and excess usage budgets plus observed elapsed-time expiry before handoff | Durable capacity, fencing and queue/approval deadlines |

## Actual verification

| Check | Result |
| --- | --- |
| Baseline unit discovery | **PASS**. 55 executed and passed, 0 failures, 0 errors, 0 skipped, 0.030 s, exit 0. |
| First full unit run | **PASS**. 79 executed and passed, 0 failures, 0 errors, 0 skipped, 0.050 s, exit 0. |
| Final unit run | **PASS**. 79 executed and passed, including 24 workflow tests. 0 failures, 0 errors, 0 skipped, 0.047 s, exit 0. Timing is the unittest-reported duration. |
| Compilation and imports | **PASS**. Compiled 17 Python files in memory and imported 17 modules, exit 0. |
| Protected SHA-256 checks | **PASS**. Both values below matched at baseline and after implementation, exit 0. |
| Requirements traceability | **PASS**. Four specification files matched `HEAD` byte for byte. The mapping retained 35 requirements, 35 acceptance criteria and 35 planned tests, with 19 P0, 13 P1 and 3 P2 priorities, exit 0. |
| Git diff and whitespace | **PASS**. Reviewed four tracked edits and three new files. Tracked and index whitespace checks returned exit 0. No-index checks reported zero whitespace diagnostics on each new file and returned Git exit 1 for the differences against `/dev/null`. |
| Documentation links | **PASS**. Relative file targets resolved in all five affected Markdown files, exit 0. |
| HTTP, PostgreSQL, end-to-end and research checks | **NOT RUN**. Database-dependent implementation is **BLOCKED** pending AC-035. |

```text
AGENTS.md                         E6554D4DFC2871BE1CEF2D4E7AD53CA761F8D9D3CF1A50C348056796766CC99C
docs/planning/roadmap-55-days.md   17B87B5C7706F4EF344D5AF9951CD0D062AFF89DB2B9C5126102E14E2F6E8470
```

Verification commands executed from the repository root:

```powershell
git rev-parse --show-toplevel --abbrev-ref HEAD --short HEAD
git rev-parse --short HEAD
(git ls-files | Measure-Object).Count
(git ls-tree -r --name-only HEAD | Measure-Object).Count
git status --porcelain=v1
git status --short --branch
python --version
Get-FileHash -Algorithm SHA256 -LiteralPath 'AGENTS.md','docs/planning/roadmap-55-days.md'
python -B -c "import runpy, sys; sys.path.insert(0, 'src'); runpy.run_module('unittest', run_name='__main__')" discover -s tests/unit -v
git diff --check
git diff --cached --check
git diff --stat
git diff -- README.md CHANGELOG.md docs/evidence/README.md docs/planning/implementation-backlog.md
git diff --no-index --check -- /dev/null src/agentguard/workflow.py
git diff --no-index --check -- /dev/null tests/unit/test_workflow.py
git diff --no-index --check -- /dev/null docs/evidence/stage-03-build-workflow.md
```

Repository reads used `Get-Content` and `rg`. Three `python -B -` scripts compiled and imported source and test modules via `compile`, `pkgutil` and `importlib`, compared the committed traceability, acceptance, functional and nonfunctional requirements files via `git show HEAD:<path>` before counting their IDs and priorities, and verified relative documentation file targets.

## Files and status

| File | Change |
| --- | --- |
| `src/agentguard/workflow.py` | Added the workflow, ports and typed outcomes. |
| `tests/unit/test_workflow.py` | Added synthetic assembly tests and spies for port calls and external I/O. |
| `docs/evidence/stage-03-build-workflow.md` | Added this evidence record. |
| `README.md`, `CHANGELOG.md` | Recorded the pre-dispatch slice and current application status. |
| `docs/evidence/README.md`, `docs/planning/implementation-backlog.md` | Indexed the evidence, recorded the completed offline sequence and retained the feasibility gate. |

This slice demonstrates dependency injection, immutable dataclasses, task and authority scope checks, conservative provenance, and fail-closed decision handling. Its deterministic fixtures provide a baseline for future research on workflow correctness and independent policy enforcement. There are no held-out results, measured security effects or performance benchmark results. Authentication, effective database authorization and row-level security, admission transactions, durable idempotency, trusted database UTC, approval consumption, ticket mutation, commitment, recovery and durable audit evidence remain outstanding.

The task remains in Stage 03 — Build. Maintainer review is pending. `main` remains at `fa374ce`, one commit ahead of the local `origin/main` tracking ref. All seven task files are unstaged and the task has no related commit. The next backlog task is the separately authorized native PostgreSQL AC-035 feasibility rehearsal. Record a measured **PASS** before starting database-dependent implementation and recheck at release. AC-035 is **NOT RUN**.
