# Design-stage entry

| Field | Record |
| --- | --- |
| Task | AG-DESIGN-001 |
| Date and environment | 2026-12-19, local Windows workspace with managed workspace-write permissions. |
| Objective | Close Understand and initialize Stage 02 — Design with a verified baseline and a documented maintainer decision. |
| Prompt summary | Verify the published baseline locally, update the authorized lifecycle instructions and current-state records, and outline the Design work and outstanding verification. |
| Actual model and reasoning effort | **NOT VERIFIED**. |
| Additional financial budget | INR 0. |
| Human review | Madhamsetty Gopichand explicitly approved the Understand exit, Design entry and scoped AGENTS.md updates in AG-DESIGN-001. The independent Design review and any Build approval are pending. |
| Related Git commit | Published Understand baseline `2497d83fa9ab9c8ea2d9256ee993df768edaf702`. The Design entry changes are local and unstaged. |

## Approval and baseline

The Understand review was **PASS** and the reported Design readiness verdict was **PASS WITH CONDITIONS**. The focused rereview resolved AG-R01, authorization and approval ordering, and AG-R03, effect reconciliation and capacity recovery, at the requirements level. The maintainer confirmed publication of the reviewed discovery package at `2497d83`. The prior evidence records the rereview outcome and checksum at the time of publication preparation. [Remediation record](stage-01-remediation.md) · [Publication preparation record](stage-01-publication-preparation.md)

Local Git verification matched the task's baseline. The Git root matched the authorized workspace, the branch was `main`, the worktree and index were clean, and all 36 committed files matched their baseline blobs. `HEAD` and the locally recorded `refs/remotes/origin/main` both resolved to the published baseline, with zero commits ahead or behind. The configured fetch and push remote was checked from local Git metadata. [Origin on GitHub](https://github.com/gopi9753/agentguard-ai.git)

| AGENTS.md version | SHA-256 |
| --- | --- |
| Understand baseline | `3BE558B45E262187152E61EB8FECE4B934D5547BBC0C062EE0AD2931A6A698EF` |
| Design entry | `188DC08D25C6A284A8CFB8F28974B25D260BD44DFDE9177792134049F3D6EDC4` |

## Authorized changes and boundaries

- Updated Section 1 of [AGENTS.md](../../AGENTS.md) to record Design and Section 25 to define the stage boundaries. All 25 section headings and the UTF-8 and CRLF format were preserved.
- Updated [README.md](../../README.md), [CHANGELOG.md](../../CHANGELOG.md), the [lifecycle gates](../planning/lifecycle-stage-gates.md), the [assumptions and open questions](../understand/14-assumptions-and-open-questions.md) and the [evidence index](README.md). Created this Design entry record.
- Anchored the new decision to the reviewed discovery commit and preserved the historical Understand evidence as recorded. The approved requirements and priorities remain at the baseline. The contribution and security guides still use discovery-stage wording and are outside this task's authorized file list.

Design permits requirements review, architecture and contract documentation, threat modeling, resource and verification planning, authoritative documentation review, and non-executable diagrams and illustrative pseudocode. Build is **BLOCKED** pending explicit maintainer approval. Design bars implementation, software and dependency installation, database provisioning, service and container starts, model downloads, benchmarks, experiments, paid resources, unapproved external writes and automatic staging, commits or pushes. The requirements-level security review supplies evidence of specification coverage. Evidence of enforcement requires runtime verification. [Engineering instructions](../../AGENTS.md) · [Lifecycle stage gates](../planning/lifecycle-stage-gates.md)

## Planned Design sequence

1. High-level architecture. Map the approved synthetic support workflow to component boundaries, trust boundaries and data flows.
2. Low-level component architecture. Define component responsibilities, interfaces and dependency direction.
3. Database architecture and tenant isolation. Define the domain model, persistence schema, tenant scoping and transaction and concurrency invariants.
4. API and identity contracts. Specify versioned schemas, the identity and role model, authorization boundaries and error contracts.
5. Agent runtime, RAG and MCP architecture. Define orchestration, provider and tool boundaries, authorized retrieval and the planned MCP integration.
6. Security and threat modeling. Document STRIDE and AI-specific risks, policy and approval enforcement, and audit and observability boundaries.
7. State machine and failure recovery. Specify transitions, commitment, receipt reconciliation, retry behavior and capacity recovery.
8. Research and evaluation architecture. Specify fixture structure, review, split isolation and measurement design.
9. Test and resource feasibility strategy. Map requirements to checks and plan the native PostgreSQL rehearsal and lightweight execution profile.
10. Independent Design review. Review the pinned design candidate, record findings and residual risks, and submit the gate evidence for a maintainer decision.

The [55-day roadmap](../planning/roadmap-55-days.md) is an estimate contingent on approvals, available time, resource feasibility and verification.

## Remaining verification conditions

| Condition | Status and required evidence |
| --- | --- |
| Native PostgreSQL resource feasibility | **NOT RUN**. Measure the rehearsal against AC-035 in an authorized later stage. [Technical constraints](../understand/12-technical-constraints.md) |
| Python and database driver compatibility | **NOT RUN**. Confirm the candidate versions and repeat the setup on the supported Windows profile. |
| One-worker application and database coexistence | **NOT RUN**. Measure memory, disk and setup reproducibility with the one-worker rehearsal. |
| Database-backed integration testing | **NOT RUN**. Obtain the scoped feasibility smoke results and later verify the real PostgreSQL suite. Database-dependent P0 Build requires a measured feasibility PASS. [Acceptance criteria](../understand/11-acceptance-criteria.md) |
| Local-model feasibility | **NOT RUN**. Measure headroom and check license and resource fit when authorized. |
| Docker functionality if required | **NOT RUN**. Verify engine operation if the selected packaging path needs it. |
| Research fixture ground truth | Independent review is pending. Resolve or exclude ambiguous labels before freezing the fixtures. |
| Final experimental protocol and scoring | Finalization is pending. For E-01, measure the primary unauthorized-effect endpoint as binary per logical action opportunity and report duplicate effects separately. [Research protocol](../../research/research-protocol.md) |
| Held-out experimentation | **NOT RUN**. Execution requires the finalized protocol, reviewed and frozen fixtures, frozen scoring rules and later explicit authorization. |

Application functionality is **NOT IMPLEMENTED**. Runtime verification and research experiments are **NOT RUN**.

## Verification results

| Check | Result | Observed result |
| --- | --- | --- |
| Original Git baseline | PASS | Clean `main`, 36 files matching their baseline blobs, and `HEAD` and local `origin/main` at `2497d83fa9ab9c8ea2d9256ee993df768edaf702`. The ahead/behind output was `0 0`. |
| Instruction scope and checksum | PASS | All 25 numbered headings match. Section 1 differs by the stage value only. Section 25 matches the 23 allowed and 12 prohibited activities in the brief. The final hash is recorded above. |
| Lifecycle gate | PASS | Design is active. Section 25 and the current stage records require explicit Build approval. |
| Requirement integrity | PASS | The requirements, product index, scope, backlog, acceptance and research protocol files match the baseline. Verified 24 functional and 11 nonfunctional requirements, 35 reciprocal acceptance mappings and 35 unique planned tests. P0 19, P1 13, P2 3. |
| Historical evidence | PASS | Five historical evidence records are byte-identical to the published baseline. |
| Markdown links and text | PASS | All 211 repository-local link occurrences resolved. Nine external link occurrences were outside the local check. All 37 project files decoded as strict UTF-8, including 34 Markdown files. Git whitespace checks passed with CRLF permitted for AGENTS.md only. A direct check covered the new Markdown file. |
| Sensitive information | PASS | Zero findings across 10 indicator categories in added text, including machine-local paths, credential forms and private network addresses. The pattern scan has limited detection coverage. |
| Task and Git boundaries | PASS | Six authorized modifications and one new Markdown record. No application code, dependency installations, model downloads, service starts, experiments or external resources. Zero staged changes. HEAD and the recorded upstream commit remain at the baseline. No commits or pushes were performed. |
| Runtime verification and research experiments | NOT RUN | The verification performed here covers documentation, repository integrity and authorization scope. |
| Build entry | BLOCKED | Explicit maintainer approval is pending. Database-dependent P0 work also requires a measured AC-035 feasibility PASS. |

### Commands and limitations

- Read the task brief, AGENTS.md and the relevant requirement, planning, evidence and research records with PowerShell `Get-Content`. Used `rg --files --hidden -g '!.git'` for inventory and `rg -n` for focused searches. A Windows file-path wildcard in an evidence search was rejected. The search succeeded with an `rg -g` filter.
- Verified repository state with `git rev-parse --show-toplevel`, `git branch --show-current`, `git status`, `git remote -v`, `git log -1`, `git rev-parse --verify refs/remotes/origin/main`, `git rev-list --left-right --count HEAD...origin/main` and `git ls-tree`. The publication record relies on maintainer confirmation and local tracking metadata.
- Used `Get-FileHash -Algorithm SHA256 -LiteralPath AGENTS.md` for the before-and-after checksums, `git check-attr text eol -- AGENTS.md` for the preservation rule and `git ls-files --eol` for observed line endings. Git reported `i/crlf w/crlf attr/-text` for AGENTS.md. Ran `git -c core.whitespace=blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol diff --check -- AGENTS.md` and `git -c core.whitespace=blank-at-eol,blank-at-eof,space-before-tab diff --check -- . ':(exclude)AGENTS.md'`. Both returned exit 0 with empty output.
- Used Python 3.12.10 through standard input to preserve all instruction bytes outside the authorized changes and to verify the result independently against the published file and task brief. The verifier ran `git cat-file blob` for each baseline file, used `git ls-files` to check tracked, untracked and ignored paths, and parsed requirement and test traceability. It also checked strict UTF-8, line endings, whitespace, local Markdown links and sensitive-information indicators. Markdown documentation updates used workspace patches. The verifier left no repository file.
- Reviewed `git diff`, `git diff --name-status` and `git diff --stat`, confirmed an empty `git diff --cached --exit-code`, and checked final state with `git --no-optional-locks status --short --branch --untracked-files=all`. The final status showed six unstaged modifications and the one untracked evidence document on `main...origin/main`.

The verification demonstrates checksum provenance, scoped change control and requirements traceability. The next Design task is the high-level architecture of the approved synthetic support workflow, with the component responsibilities, trust boundaries and control-critical data flows mapped to P0 requirements.
