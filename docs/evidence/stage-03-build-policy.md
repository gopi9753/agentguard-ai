# Stage 03 independent policy evaluator

| Field | Record |
| --- | --- |
| Task | AG-BUILD-004 · 2026-12-20 · Stage 03 Build · Local Windows, managed workspace-write |
| Objective | Implement and verify independent, database-free policy evaluation for a bound synthetic support action. |
| Prompt summary | Verify the baseline, implement immutable contracts and explicit fail-closed decisions, test authority and approval semantics, and preserve approved requirements and evidence. |
| Model and reasoning effort | Actual selected model **NOT VERIFIED**. Actual reasoning effort **NOT VERIFIED**. |
| Git baseline | Clean index and working tree on `main` at `45d0496d56073c3ecc11df4e9d0cb6cd04e6ad47`, tracking the local `origin/main` reference, with 66 committed files. |
| Human review | The maintainer authorized AG-BUILD-004 within Build. Implementation review is pending. There is no AG-BUILD-004 commit. |
| Additional financial expenditure | INR 0. |

## Contracts and decisions

- `Policy.evaluate(AuthoritySnapshot, ActionBinding)` evaluates the concrete `ActionBinding` used for the design's bound action. The caller validates the unbound provider proposal, then binds its existing `CanonicalAction` to the expected operation. The evaluator receives neither model answer text nor provider claims. It accepts only the implemented `ticket.acknowledge@1` action and compares the complete operation and ticket against the independently supplied scope. [Domain contract](../design/02-domain-and-data-model.md#domain-contracts) · [Provider boundary](../../src/agentguard/domain/provider.py)
- `AuthoritySnapshot` carries the expected operation, resolved requester and assigned executor, effective permission facts and whether the fixture ticket exists and is open. The requester needs run submit, ticket read and ticket submit grants. The assigned executor needs a grant for the exact tool version. Tenant agreement and both actor scopes are checked separately. The caller supplies facts for active identities and current policy in the future integration. A missing snapshot, missing grants or unknown ticket state denies eligibility. [Identity contracts](../design/03-api-and-identity-contracts.md#local-authentication-and-authority) · [Runtime action constraints](../design/04-agent-rag-mcp-design.md#runtime)
- `PolicyVersion` identifies the single support policy family by tenant and positive version, consistent with the planned composite key. `Policy` holds an immutable set of exact tool-version rules. An absent version or absent applicable rule denies by default. For an eligible action, explicit `DENY` takes precedence over `REQUIRE_APPROVAL`, which takes precedence over `ALLOW`. The set is order-independent and the evaluator has no built-in grant. [System architecture](../design/01-system-architecture.md) · [Authorization requirements](../understand/07-functional-requirements.md)
- Each `Decision` carries an outcome, a stable reason and applicable policy, rule and action binding. Cross-tenant and mismatched-operation denials omit the unverified bindings. A `REQUIRE_APPROVAL` result exposes the existing `ApprovalBinding` for that action and policy version. The synthetic unit rule exercises this outcome without activating escalation or changing the documented low-risk acknowledgment behavior. A later approval service must establish separate human authority. [Policy implementation](../../src/agentguard/domain/policy.py) · [Approval design](../design/05-security-and-threat-model.md#approval-deadline-and-commitment)

Frozen slotted dataclasses, typed enums and immutable sets support exact value comparison and deterministic tests. The evaluator uses supplied facts instead of acquiring authority, reading a clock or dispatching work. Fixture facts are suitable for unit tests. Production provenance and freshness depend on the guarded data path.

## Files

- Added the [policy evaluator and contracts](../../src/agentguard/domain/policy.py), [policy unit tests](../../tests/unit/test_policy.py) and this evidence record.
- Updated the [project README](../../README.md), [changelog](../../CHANGELOG.md), [evidence index](README.md) and [implementation backlog](../planning/implementation-backlog.md).

## Unit evidence and requirement mapping

The mappings describe partial component evidence. All 35 planned acceptance tests are **NOT RUN**. [Requirements and tests](../design/09-requirements-traceability.md)

| Unit group | P0 requirements and planned tests | Observed component behavior |
| --- | --- | --- |
| Exact tool, schema, ticket and operation binding | FR-005 · AC-005/T-005, FR-006 · AC-006/T-006 | Rejects unbound or unsupported inputs and mismatched operations. A valid candidate targets its exact open fixture ticket. |
| Actor scope, tenant agreement and missing permission facts | FR-001 · AC-001/T-001, FR-006 · AC-006/T-006, NFR-001 · AC-025/T-025 | Rejects wrong requester, wrong assigned executor, cross-tenant facts and missing grants. Database identity and tenant isolation are pending. |
| Default deny, explicit rules, precedence, stable results and provider claims | FR-006 · AC-006/T-006, NFR-002 · AC-026/T-026 | Allow needs a matching rule and scope. A denial overrides other matching rules. Provider claims confer no authority. |
| Synthetic approval, separate approver and policy version | FR-007 · AC-007/T-007 | Approval takes precedence over allow. The result binds the exact action and version, and reuses the separate-human structural check. Durable approval and expiry enforcement are pending. |
| Immutability and absence of external I/O or execution | FR-006 · AC-006/T-006, NFR-002 · AC-026/T-026 | Typed values reject mutable or coerced fields. The three decisions passed with file, socket, database, process and wall-clock entry points guarded. |

## Actual verification

All unit runs used Python 3.12.10 from the repository root in PowerShell.

```powershell
python -B -c "import runpy, sys; sys.path.insert(0, 'src'); runpy.run_module('unittest', run_name='__main__')" discover -s tests/unit -v
```

| Run | Executed | Passed | Failed | Errors | Skipped | Exit code | Unittest elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 39 | 39 | 0 | 0 | 0 | 0 | 0.030 s |
| First full suite | 55 | 55 | 0 | 0 | 0 | 0 | 0.041 s |
| Final full suite | 55 | 55 | 0 | 0 | 0 | 0 | 0.030 s |

Each unit run reported `OK`. No unit-test failures required correction. The final suite includes 16 new policy tests and all 39 baseline tests.

The isolated integrity command exited 0 and reported the following.

```text
PASS: Git scope, tracked diff, all changed-file whitespace and local Markdown file links
PASS: protected checksums and 11 historical evidence blobs
PASS: 35 requirements / 35 criteria / 35 planned tests; P0 19, P1 13, P2 3
PASS: compiled 15 sources, imported 10 source modules, checked package metadata and Python 3.12.10
```

| Integrity check | Result |
| --- | --- |
| Syntax, imports and layout | **PASS**. In-memory compilation covered 15 Python files and isolated imports covered 10 package modules under `src/agentguard`. Package discovery, Python version floor and the empty runtime dependency list were verified from `pyproject.toml`. |
| Engineering instructions | **PASS**. SHA-256 `E6554D4DFC2871BE1CEF2D4E7AD53CA761F8D9D3CF1A50C348056796766CC99C`. |
| Original roadmap | **PASS**. SHA-256 `17B87B5C7706F4EF344D5AF9951CD0D062AFF89DB2B9C5126102E14E2F6E8470`. |
| Historical evidence | **PASS**. The 11 prior evidence records match their baseline Git blobs byte for byte. The index adds one entry. |
| Requirement integrity | **PASS**. The approved registers and traceability matrix match baseline Git blobs. The 35 requirements, 35 criteria and 35 planned tests retain their mappings and priorities of 19 P0, 13 P1 and 3 P2. |
| Git scope, whitespace and links | **PASS**. HEAD and the index retain the baseline. Four tracked document edits and three new files match the task scope. Tracked and new file whitespace checks passed. Local file links in the changed documents resolve. |

Repository inspection included `git status --short --branch --untracked-files=all`, `git rev-parse --show-toplevel HEAD`, `git log -8 --oneline`, `git ls-files`, `git ls-files --eol`, `git diff --cached --exit-code`, `git diff --stat`, `git diff`, `git -c core.whitespace=cr-at-eol diff --check` and `Get-FileHash -Algorithm SHA256 AGENTS.md,docs/planning/roadmap-55-days.md`. Inspection used `Get-Content`, `rg`, `rg --files`, `Get-Date -Format 'yyyy-MM-dd'` and `python --version`. The isolated `python -I -B -` check used `compile`, source imports, `tomllib`, Git blob reads, checksums and register parsing. Package build, static type checking, code coverage and external linting are **NOT RUN**.

## Security, research and remaining work

- An `ALLOW` result classifies the supplied snapshot. The future executor must recheck current requester, executor, policy and any required approval under the tenant gate before dispatch and effect commitment. Authentication, database tenant enforcement, trusted UTC, approval consumption, ticket mutation, transaction ordering and durable audit evidence remain outside this component. [Authorization ordering](../design/05-security-and-threat-model.md#ag-r01-authorization-ordering)
- `ticket.escalate@1` stays unavailable. Its exact v1 fields and synthetic queue allowlist require maintainer approval before implementation. Database-dependent work remains **BLOCKED** until a separately authorized AC-035/T-035 rehearsal records a measured PASS. AC-035/T-035 is **NOT RUN**. [Implementation backlog](../planning/implementation-backlog.md)
- For the planned contained E-01 study, the evaluator can supply repeatable eligibility and reason codes for arm B against arm A's schema-only baseline. Arm C would also use the exact approval binding. The harness would hold proposal bytes, initial state and containment fixed across arms, label eligibility independently and verify durable effects separately. Experiments and held-out data are **NOT RUN**. The unit cases provide no empirical effect rates or real-model reliability results. [Research protocol](../../research/research-protocol.md#e-01-treatment-arms)
- The next proposed Build task is to assemble the database-independent workflow and v1 request/result contracts. Exercise denial without dispatch, approval pause and eligible handoff as an execution intent using fakes. [Database-independent Build sequence](../planning/implementation-backlog.md#database-independent-build-sequence)
