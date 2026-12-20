# Stage 03 typed AI provider and deterministic mock

| Field | Record |
| --- | --- |
| Task | AG-BUILD-003 · 2026-12-20 · Stage 03 Build · Local Windows, managed workspace-write |
| Objective | Implement and verify the database-independent provider contract and offline mock for the synthetic support workflow. |
| Prompt summary | Verify AG-BUILD-002, add typed generation and strict candidate validation, test deterministic fixtures and failures, and preserve approved requirements and historical records. |
| Model and reasoning effort | Actual selected model **NOT VERIFIED**. Actual reasoning effort **NOT VERIFIED**. |
| Git baseline | Clean `main` at `9929ad44a174802782c5d8e0dbf8c7b2d6013103`, two commits ahead of the local `origin/main` reference. No AG-BUILD-003 commit. |
| Human review | Build authorized in AG-BUILD-001. AG-BUILD-003 is pending maintainer review. |

## Implemented contracts

- `Provider.generate(ModelInput) -> ModelOutput` is a standard-library protocol injected through `generate_response`. Expected adapter failures use `ProviderError` with stable codes for unavailability, timeout, budget exhaustion, unsupported input and invalid output. The mock can script timeout and unavailability without waiting or making I/O calls.
- `ModelInput` reuses `SupportRequest` and carries the `support.response.v1` schema, caller-selected ordered source units and remaining step, usage and time budgets. The P0 limits are five chunks of up to 800 characters each, 4,000 context characters, ten remaining steps, 8,000 remaining mock units and up to 15 minutes of remaining workflow time. Zero in any remaining budget stops the call. Chunks have exact source UUID, document UUID, version and ordinal references. The full ordered dependency set remains available independently of citations.
- `ModelOutput` carries provider version, usage, a cited answer or `insufficient_evidence`, and at most one `ActionProposal`. Usage identifies its unit and distinguishes mock units from future token-based adapters. A cited answer requires references and is limited to 4,000 characters as a component-level guard. A gap carries neither citations nor a proposal. Frozen slotted values and tuples preserve value equality and inputs. Default representations omit source text, question text and candidate payloads.
- Constructors validate value shapes. The deterministic mock constructs typed `ModelOutput` objects directly from synthetic fixtures and the supplied `ModelInput`. The calling boundary validates the exact output type, usage unit and ceiling, membership of every citation in the supplied context, and proposal ticket equality. It converts constructor rejections during generation to a typed invalid-output error. The proposal wraps the existing canonical acknowledgment shape, with the state change implied by the fixed tool and no free-form parameters. The runtime will bind it to the operation and evaluate policy independently.
- The offline `support-mock/1` adapter recognizes a synthetic acknowledgment request and a synthetic return-window question. It casefolds and collapses whitespace only for question lookup. The submitted request retains its original text. The first offered chunk matching the fixture rule exactly supplies the citation. The returns answer proposes no mutation. Unknown questions or missing matching evidence produce a gap. Mock usage is the character count of the original question, all context text and any answer text. The adapter uses no randomness, clock or external state.

**Correction recorded in AG-PUB-003.** The original evidence attributed raw-response decoding to the deterministic mock. Decoding applies to adapters that receive raw provider payloads. The mock creates its typed result directly in `DeterministicMockProvider.generate`. [Mock implementation](../../src/agentguard/providers/mock.py) · [Provider boundary](../../src/agentguard/domain/provider.py)

The implementation separates an adapter protocol, immutable data and structural validation from fixture generation. This exercises dependency injection, strict typing, safe error taxonomy and deterministic unit testing. The workflow will own deadlines and aggregate accounting. The time field and scripted timeout test do not enforce elapsed time on an arbitrary future adapter. Citation validation checks reference membership. The mock's exact fixture rule provides the tested answer support. Semantic validation and reauthorization for future adapters and persisted results remain runtime responsibilities. [Runtime design](../design/04-agent-rag-mcp-design.md#runtime) · [Domain contracts](../design/02-domain-and-data-model.md#domain-contracts)

## Files

- Created the [provider contract and boundary](../../src/agentguard/domain/provider.py), [adapter package](../../src/agentguard/providers/__init__.py), [deterministic mock](../../src/agentguard/providers/mock.py) and [provider unit tests](../../tests/unit/test_provider.py).
- Created this evidence record. Updated the [project README](../../README.md), [evidence index](README.md) and [implementation backlog](../planning/implementation-backlog.md).

## Unit evidence and requirement traceability

Coverage is partial for the listed requirements. The 35 planned acceptance tests are **NOT RUN**. [Requirements traceability](../design/09-requirements-traceability.md) · [Acceptance criteria](../understand/11-acceptance-criteria.md)

| Unit group | Requirements and planned tests | Observed behavior and boundary |
| --- | --- | --- |
| Input, structured output, immutability, repeatability and fixture normalization | FR-003 · AC-003/T-003, NFR-008 · AC-032/T-032 | Valid typed calls return stable results. Rejects untyped inputs, duplicate evidence and malformed output. Preserves caller values. Workflow-level conformance and release checks are pending. |
| Source references, dependency order and abstention | FR-004 · AC-004/T-004 | Preserves exact offered version and chunk identifiers, rejects mismatched references, and returns a gap for missing or irrelevant evidence. Retrieval, tenant enforcement and revocation are pending. |
| Acknowledgment, mismatched ticket, unknown tools, versions and escalation | FR-005 · AC-005/T-005 | Reuses the fixed acknowledgment shape and rejects unsupported proposals. Registry, actual dispatch and prepared-result verification are pending. |
| Typed failures and bounded input and usage | FR-003 · AC-003/T-003, FR-011 · AC-011/T-011, NFR-004 · AC-028/T-028 | Detects exhausted budgets, wrong unit, over-budget output, unavailable provider and scripted timeout. Fallback, real elapsed-time enforcement and workflow capacity checks are pending. |
| No effect capabilities or external calls during mock generation | NFR-002 · AC-026/T-026 | Mock generation passed with file, socket, database and process entry points guarded. The candidate carries no authority or execution capability. Independent policy and effect isolation are pending. |
| Scripted fixture repeatability | FR-010 · AC-010/T-010 | Unit fixtures produce repeatable answers, references, proposals and gaps. The frozen regression bundle and simulator effect checks remain pending. |

## Actual verification

All test runs used Python 3.12.10 and the following command from the repository root in PowerShell.

```powershell
python -B -c "import runpy, sys; sys.path.insert(0, 'src'); runpy.run_module('unittest', run_name='__main__')" discover -s tests/unit -v
```

| Run | Executed | Passed | Failed | Errors | Skipped | Exit code | Unittest elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 23 | 23 | 0 | 0 | 0 | 0 | 0.012 s |
| First full suite | 39 | 39 | 0 | 0 | 0 | 0 | 0.060 s |
| Final full suite | 39 | 39 | 0 | 0 | 0 | 0 | 0.034 s |

All three runs reported `OK`. No test failures required correction. An isolated `python -I -B -` verification compiled 13 sources in memory and imported nine package modules directly from `src`. It checked the source layout, package metadata, scoped changes, Markdown links, whitespace, protected file bytes, and requirement, criterion and test identifiers. External linting, static type checking, coverage, package builds and end-to-end tests were **NOT RUN**.

| Integrity check | Result |
| --- | --- |
| Workspace, Git root, branch, HEAD and index | **PASS**. Repository root matches the working directory. HEAD stayed at `9929ad4` on `main`. Index clean. Five new files and three tracked edits in the working tree. |
| Engineering instructions | **PASS**. SHA-256 `E6554D4DFC2871BE1CEF2D4E7AD53CA761F8D9D3CF1A50C348056796766CC99C`. |
| Original roadmap | **PASS**. SHA-256 `17B87B5C7706F4EF344D5AF9951CD0D062AFF89DB2B9C5126102E14E2F6E8470`. |
| Historical evidence | **PASS**. Ten prior evidence records match their HEAD blobs byte for byte. The evidence index adds AG-BUILD-003. |
| Traceability | **PASS**. Registers and matrix match HEAD. All 35 requirements, 35 criteria and 35 planned tests retain their mappings, with 19 P0, 13 P1 and 3 P2 requirements. |
| Whitespace and links | **PASS**. `git -c core.whitespace=cr-at-eol diff --check` passed. The verification script also checked new files and local Markdown link targets. |

Inspection commands included `Get-Location`, `Get-Content`, `Get-Date -Format 'yyyy-MM-dd'`, `rg --files`, `rg -n`, `python --version`, `git rev-parse --show-toplevel`, `git rev-parse --short HEAD`, `git branch --show-current`, `git log -1 --format=%H`, `git status --short --branch --untracked-files=all`, `git status --porcelain=v1 --untracked-files=all`, `git diff --cached --exit-code`, `git diff --check`, `git ls-files --eol`, and `Get-FileHash -Algorithm SHA256 -LiteralPath AGENTS.md,docs/planning/roadmap-55-days.md`. The isolated verification used Git blob reads and the standard library. Workspace patches created the changes.

## Security, research and remaining work

- The provider produces untrusted proposals only. Actor identity, tenant context, policy, approval and effects belong to the future workflow and executor. Supplied fixture context provides component-level provenance checks. Actual retrieval authorization, isolation and historical projection still need integration evidence.
- `ticket.escalate@1` remains unavailable pending review of its exact parameter schema and synthetic queue allowlist. The runnable support workflow, real LLM adapters, provider fallback and persistent execution remain **NOT IMPLEMENTED**.
- The deterministic response and failure cases can support reproducible development of the E-01 proposal stream and E-04 fault scenarios. The fixture gaps and citations also illustrate inputs to future scoring. Experiment runs, held-out results, overhead measurements and claims about real-model behavior are **NOT RUN**. Additional software expenditure was INR 0. [Research protocol](../../research/research-protocol.md)
- **AC-035/T-035 remains NOT RUN**. Database-dependent implementation stays **BLOCKED** pending a separately authorized measured pass. The next proposed Build task is the independent pure policy evaluator with supplied authority facts and explicit allow, deny and require-approval decisions. [Build sequence](../planning/implementation-backlog.md#database-independent-build-sequence)
