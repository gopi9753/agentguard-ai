# Stage 03 Python foundation

| Field | Record |
| --- | --- |
| Task | AG-BUILD-002 · 2026-12-20 · local Windows, managed workspace-write |
| Objective | Implement the database-independent Python foundation and validate the P0 identity, binding and lifecycle contracts with offline unit tests. |
| Prompt summary | Verify the approved baseline, add a `src` package with standard-library models and tests, and preserve the roadmap, historical evidence and all requirements. |
| Model and reasoning effort | Actual selected model and reasoning effort **NOT VERIFIED**. |
| Human review | Build authorized in AG-BUILD-001. This implementation is pending maintainer review. |
| Git baseline | Clean working tree and index at `f5f5b8eba0aa3c5cad0f3d0281339da1adeead67` on `main`, one commit ahead of the local `origin/main` reference. The task changes are in the local working tree. |

## Implemented contracts

- Tenant-qualified run and principal IDs, with requester, approver and reviewer as human roles and executor as a separate service identity. A human may hold multiple roles. The structural approval check requires a separate same-tenant human.
- Logical operation equality uses the full `(tenant_id, requester_id, ticket_id, key_nonce)` tuple. Nonce parsing accepts lowercase hyphenated RFC-variant UUIDv7 and preserves all bits. The attempt reference pairs the operation with its generation and bounded dispatch ordinal.
- The support request compares an exact ordered `(workflow, ticket UUID, question)` tuple. JSON ordering and escape spelling disappear on decoding. Whitespace, case and Unicode normalization differences remain significant. The question rejects NUL for compatibility with the planned JSONB storage and rejects invalid Unicode surrogate code points at the input boundary.
- The acknowledgment binding carries its known tool identity, schema version and ticket UUID. Its change is fixed by the tool. An action binding ties that value to the scoped operation, and an approval binding adds the policy version. Escalation remains unavailable because the design gives the tool name and version but omits the exact v1 parameter fields and allowed queue values. Those details need maintainer review before an escalation binding can be constructed.
- The immutable lifecycle snapshot starts with queued/unbound at revision 1. Transitions validate the caller's expected phase and revision, the coordinated phase/operation/attempt state and the two-attempt limit. The latest attempt is a logical snapshot. A retry retains the previous no-effect outcome until a new dispatch, and a reported commitment remains distinct from result projection and audit repair. Transition events cover logical ordering and assume their stated facts have been established by the caller.

Frozen slotted dataclasses and enums provide explicit value semantics. Typed errors contain stable codes and safe field names. The question and nonce are omitted from their default representations. The `src` package uses only the standard library at runtime. `pyproject.toml` declares setuptools as a packaging backend for a future build. The unit command imports directly from source.

## Files

- Created [pyproject.toml](../../pyproject.toml), the [package initializer](../../src/agentguard/__init__.py) and the [domain initializer](../../src/agentguard/domain/__init__.py).
- Created [identity.py](../../src/agentguard/domain/identity.py), [actions.py](../../src/agentguard/domain/actions.py), [execution.py](../../src/agentguard/domain/execution.py) and [errors.py](../../src/agentguard/domain/errors.py).
- Created [test_identity.py](../../tests/unit/test_identity.py), [test_actions.py](../../tests/unit/test_actions.py) and [test_execution.py](../../tests/unit/test_execution.py).
- Created this record. Updated the [README](../../README.md), [evidence index](README.md) and [implementation backlog](../planning/implementation-backlog.md).

## Unit tests and planned acceptance coverage

All listed coverage is partial. The 35 planned acceptance tests are **NOT RUN**. The approved requirement and acceptance records remain authoritative. [Traceability matrix](../design/09-requirements-traceability.md) · [Acceptance criteria](../understand/11-acceptance-criteria.md)

| Unit group | Requirements and planned tests | Observed behavior |
| --- | --- | --- |
| Identity references and roles | FR-001 · AC-001/T-001, NFR-001 · AC-025/T-025 | Distinct tenant-qualified values, valid human role overlap and rejection of executor/human role mismatches. |
| Operation identity and submission | FR-002 · AC-002/T-002, FR-008 · AC-008/T-008, NFR-005 · AC-029/T-029 | Exact request equality, strict typed fields, input limits, full nonce and namespace separation. |
| Action and approval binding | FR-005 · AC-005/T-005, FR-007 · AC-007/T-007 | Fixed acknowledgment values, wrong target/version rejection, exact run/operation/policy comparisons and rejection of self-issued or wrong-tenant actors. |
| Run, operation and attempt rules | FR-008 · AC-008/T-008, NFR-004 · AC-028/T-028, NFR-005 · AC-029/T-029, NFR-006 · AC-030/T-030 | Valid and forbidden transitions, stale expectations, uncertainty, confirmed closure, bounded retry, delayed projection and terminal audit repair. |

## Verification

```powershell
python -B -c "import runpy, sys; sys.path.insert(0, 'src'); runpy.run_module('unittest', run_name='__main__')" discover -s tests/unit -v
```

| Run | Executed | Passed | Failed | Errors | Skipped | Exit code | Reported elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 23 | 23 | 0 | 0 | 0 | 0 | 0.010 s |
| Final | 23 | 23 | 0 | 0 | 0 | 0 | 0.009 s |

Both runs reported `OK`. No unit-test failures required correction. Python 3.12.10 was verified with `python --version`. An isolated `python -I -B -` check compiled all nine Python sources in memory, imported six package modules from `src`, validated the unit layout and TOML metadata, and exited 0. Package build, external linting, static type checking and coverage measurement were **NOT RUN**.

| Integrity check | Result |
| --- | --- |
| Git root, branch, baseline, status and index | **PASS**. The workspace and Git root match. HEAD stayed at `f5f5b8e`. The index remains clean and `main` is ahead by one pre-existing commit. |
| Engineering instructions | **PASS**. SHA-256 `E6554D4DFC2871BE1CEF2D4E7AD53CA761F8D9D3CF1A50C348056796766CC99C`. |
| Original 55-day roadmap | **PASS**. SHA-256 `17B87B5C7706F4EF344D5AF9951CD0D062AFF89DB2B9C5126102E14E2F6E8470`. |
| Historical evidence | **PASS**. The nine prior evidence records match HEAD byte for byte. The evidence index adds the foundation record. |
| Traceability | **PASS**. Requirement registers, acceptance criteria and traceability matrix match the baseline. All 35 requirement, criterion and planned test identifiers map consistently. Priorities remain 19 P0, 13 P1 and 3 P2. |
| Change scope and whitespace | **PASS**. Eleven new files and three tracked edits. Tracked diff and changed-file whitespace checks passed. Local links in changed Markdown resolve. |

Commands included `Get-Location`, `Get-Content`, `rg --files`, `rg -n`, `git rev-parse --show-toplevel`, `git branch --show-current`, `git log -1`, `git status --porcelain=v1 --untracked-files=all`, `git diff --cached --exit-code`, `git ls-files --stage -z`, `git ls-files --eol`, `git -c core.whitespace=cr-at-eol diff --check` and `Get-FileHash -Algorithm SHA256`. A `python -B -` verification script compared HEAD blobs and the index, counted and matched traceability rows, and checked changed file scope, whitespace and Markdown links. Workspace patches and a small `python -B -` edit supplied the code and test annotations. An initial `rg` command with an unexpanded Windows file glob reported error 123. Targeted searches of the named Design evidence files succeeded.

## Resources and remaining work

- The authorized Windows workspace ran both suites sequentially. The initial `Get-CimInstance Win32_OperatingSystem` query failed with access unavailable. A read-only Windows `GlobalMemoryStatusEx` call through `ctypes` measured **0.79 GiB available of 7.34 GiB usable** at one point during the task. The brief's prior observation was 0.57 GiB. Test timings are unittest output. Peak RAM, CPU, GPU and disk were unmeasured. Additional software expenditure was INR 0.
- Authentication, effective authorization, tenant isolation, nonce first-use freshness, trusted clock behavior, durable idempotency, fence enforcement, transaction commitment and concurrency require their own application and PostgreSQL evidence. The foundation supplies pure values and transition rules. The API, provider, policy executor and runnable workflow are **NOT IMPLEMENTED**.
- **AC-035 / T-035 remains NOT RUN.** Database-dependent implementation is **BLOCKED** pending a separately authorized measured PASS and later release reconfirmation. Research experiments remain **NOT RUN**. The contracts provide testable building blocks for later comparisons of runtime correctness and recovery.
- The task demonstrates typed values, strict parsing, canonical equality, explicit state transitions and deterministic unit testing. The recommended next Build task is **AG-BUILD-003**, the typed provider port and deterministic mock with bounded synthetic context. Confirm the escalation inputs before the mock emits that proposal. [Build sequence](../planning/implementation-backlog.md#database-independent-build-sequence)
