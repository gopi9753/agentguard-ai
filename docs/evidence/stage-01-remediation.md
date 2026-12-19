# Understand-stage review remediation

| Field | Record |
| --- | --- |
| Task | AG-UNDERSTAND-003 |
| Lifecycle stage | 01 — Understand |
| Objective | Remediate the requirements, research, validation and repository hygiene findings reported by AG-UNDERSTAND-002. |
| Prompt summary | Verify the workspace and immutable AGENTS.md, amend the affected specification and plans, verify inventory and traceability, and preserve the stage and publication gates. |
| Date and execution | 2026-12-18, local Windows workspace with managed workspace-write permissions. |
| Model and reasoning effort | Actual selected model and reasoning effort **NOT VERIFIED**. |
| Human review | Understand remediation authorized. Independent read-only rereview and maintainer disposition pending. |
| Related Git commit | None. The repository was and remains on unborn main. |

## Findings reported by AG-UNDERSTAND-002

The maintainer's task summary reports 0 critical, 2 high, 7 medium and 2 low findings, with two Design blockers, a research execution blocker and two publication blockers. This record uses the finding descriptions in that summary. A standalone AG-UNDERSTAND-002 review artifact was absent from the project inventory.

| Finding | Remediation and disposition |
| --- | --- |
| AG-R01 | Specified distinct principals, separate authorized human approval, commitment-time authorization and ordering against revocation, expiry and policy change. Defined consistent effect, receipt and approval consumption under competing resumes. **Design blocker pending independent rereview.** [Functional requirements](../understand/07-functional-requirements.md) · [Acceptance](../understand/11-acceptance-criteria.md) |
| AG-R02 | Specified matched A, B and C arms and deterministic approval, with B versus A primary and C versus B incremental. **Protocol amended. Research execution remains gated on a frozen design, fixtures and stage authorization.** [Research protocol](../../research/research-protocol.md) |
| AG-R03 | Distinguished pre-dispatch rejection, active execution, confirmed no effect, commitment, failure with no effect and uncertainty. Specified receipt reconciliation, stable operation identity, bounded retry and capacity release. **Design blocker pending independent rereview.** [Functional requirements](../understand/07-functional-requirements.md) · [Acceptance](../understand/11-acceptance-criteria.md) |
| AG-R04 | Required scoped writers, server event identity, immutable application events, restricted retention deletion, durable linkage and failure recovery. Added negative and fault acceptance cases. **Specified and checked in documentation.** [Quality requirements](../understand/08-nonfunctional-requirements.md) |
| AG-R05 | Applied current source authorization to persisted snippets, context, citations, derived answers, audit access and read-only replay. Added same-tenant revocation cases. **Specified and checked in documentation.** [Acceptance](../understand/11-acceptance-criteria.md) |
| AG-R06 | Added a mandatory native-first PostgreSQL feasibility gate with measured limits, reproducible setup and PostgreSQL release evidence. **Gate specified. Rehearsal pending in an authorized later stage.** [Technical constraints](../understand/12-technical-constraints.md) |
| AG-R07 | Recorded required AGENTS.md publication sanitization of the machine-local path and formatting artifacts. The local file retains its pinned checksum. **Publication blocker open.** [Open decisions](../understand/14-assumptions-and-open-questions.md) |
| AG-R08 | Recorded license selection and public repository authorization as separate unresolved maintainer decisions. **Publication blocker open.** [Open decisions](../understand/14-assumptions-and-open-questions.md) |
| AG-R09 | Defined strata, family grouping, paired discordance, denominators, incomplete outcome bounds, thresholds and RAG scoring rules. **Specified and checked in documentation.** [Research protocol](../../research/research-protocol.md) |
| AG-R10 | Added discovery of existing tools and manual evidence, matched synthetic workflow comparators, setup time and active reviewer effort. **Plan amended. Interviews and pilots remain planned.** [Market validation](../understand/15-market-validation-plan.md) |
| AG-R11 | Added PostgreSQL credential, service configuration and dump ignore rules while permitting sanitized example suffixes. **Checked with Git.** [Ignore rules](../../.gitignore) |

## File changes and decisions

- Created [this evidence record](stage-01-remediation.md).
- Updated root project guidance in [README](../../README.md), [CHANGELOG](../../CHANGELOG.md) and [.gitignore](../../.gitignore).
- Updated Understand [product requirements](../understand/06-product-requirements.md), [functional requirements](../understand/07-functional-requirements.md), [nonfunctional requirements](../understand/08-nonfunctional-requirements.md), [scope](../understand/09-scope-and-non-goals.md), [success metrics](../understand/10-success-metrics.md), [acceptance criteria](../understand/11-acceptance-criteria.md), [constraints](../understand/12-technical-constraints.md), [risk register](../understand/13-risk-register.md), [open questions](../understand/14-assumptions-and-open-questions.md), [market validation](../understand/15-market-validation-plan.md) and [integration requirements](../understand/16-integration-requirements.md).
- Updated the [backlog](../planning/implementation-backlog.md), [stage gates](../planning/lifecycle-stage-gates.md), [55-day roadmap](../planning/roadmap-55-days.md), [research protocol](../../research/research-protocol.md), [evidence index](README.md) and [original verification reference](verification-report.md).
- Preserved existing identifiers and added NFR-011, AC-035 and T-035 to make the resource gate traceable. Storage and concurrency mechanisms remain Design decisions. The effect guarantee applies to the P0 local simulator.
- Proposed 2 GiB starting available RAM, a 0.75 GiB minimum during rehearsal, a 1.25 GiB combined working-set budget and per-drive disk limits. These are planning values for maintainer review and future measurement. PostgreSQL remains required for database-sensitive release evidence.
- Proposed 12 held-out template families per stratum, a targeted 30-point reduction for the incremental approval contrast and descriptive reporting where family-level inference is unsupported. The protocol defines mock-only evidence and requires separate human or real-model evaluation for corresponding claims.

## Verification

| Check | Status | Observation |
| --- | --- | --- |
| Workspace and AGENTS.md integrity | PASS | Working directory and Git root matched the authorized workspace. Full file read and 25 numbered sections confirmed. PowerShell and Python SHA-256 matched the pinned value before and after. Git raw and filtered hashes both reported `49edcc6f03a922c8eac7868804bcd23d5430f57a`. |
| Document inventory and change scope | PASS | Baseline 33 files including 31 Markdown documents. Final 34 files including 32 Markdown documents and two Git hygiene files. Baseline hash comparison found 20 modified files and one new Markdown file, with zero removed files. All Markdown files decoded as UTF-8 and had content. |
| Behavior and planned tests | PASS | Cross-read the amendments in functional and quality requirements, acceptance criteria, scope, risk, backlog and gates. Verified authorization ordering and approval consumption, effect uncertainty and capacity recovery, audit failure behavior, source revocation and the database gate. T-006, T-007, T-008, T-028 and T-029 cover the two Design blockers at the requirements level. |
| Requirements and test traceability | PASS | 24 functional and 11 nonfunctional requirements, 35 reciprocal acceptance mappings and 35 unique planned tests. P0 19, P1 13 and P2 3. Product index and backlog each cover every requirement at its declared priority. All 13 risk rows carry scope, mitigation, evidence and owner. |
| Research and cross-reference checks | PASS | Four unique question/hypothesis/experiment mappings and three explicit E-01 arms. All 130 defined or referenced IDs across requirement, acceptance, test, risk and research namespaces resolved. All 11 review findings recorded. |
| Local Markdown links | PASS | 169 relative link occurrences resolved in the project. Seven external link occurrences excluded from the local check. |
| PostgreSQL ignore checks | PASS | Eight expected ignored paths covered the four artifact patterns at root and nested locations. Twelve expected allowed paths covered sanitized examples at root and nested locations and ordinary source or documentation. No fixture paths were created to run the checks. |
| Git state and task boundaries | PASS | Unborn main, 34 untracked files and an empty index. Only documentation and Git hygiene changed. Task actions installed no dependencies, started no services, downloaded no weights, created no external resources, created no LICENSE, and performed no staging, commits or pushes. |
| Application tests, PostgreSQL feasibility, experiments and market activity | NOT RUN | Specification and test plans only. Recorded no observed runtime, hardware feasibility, research or customer results for this task. |
| Design, research execution and publication gates | BLOCKED | Independent rereview and explicit stage authorization are pending. Research requires finalized fixtures and approval at the appropriate stage. Publication requires AGENTS.md sanitization, license selection and separate maintainer authorization. |

Pinned and observed AGENTS.md SHA-256

```text
9D5823ED2BFE23A94EF580E3C512F1055331688B0469E62F57E2B042F7AE8A9B
```

## Commands and limitations

- Ran `Get-Location`, `Get-FileHash -Algorithm SHA256 -LiteralPath AGENTS.md`, `Get-Content -Raw -LiteralPath AGENTS.md` and `Get-Content -Raw -Encoding UTF8 -LiteralPath <document>` to verify location, integrity and document content. Used `rg --files --hidden -g '!.git' -g '!**/.git/**'` for the initial inventory and `rg -n` for the review-artifact search and the focused specification cross-checks.
- Ran `git rev-parse --show-toplevel`, `git status --short --branch`, `git --no-optional-locks status --short --branch --untracked-files=all`, `git ls-files --stage` and `git rev-parse --verify HEAD` to check repository state. `git log -3 --oneline` reported that main had no commits, consistent with the unborn branch.
- Ran `git check-attr text eol -- AGENTS.md`, `git hash-object --no-filters AGENTS.md` and `git hash-object AGENTS.md` to confirm the raw and filtered object digests agreed.
- Ran Python standard-library checks through PowerShell here-strings piped to `python -`. The verifier compared the baseline SHA-256 manifest with the final workspace, decoded Markdown, parsed identifiers and traceability tables, resolved relative links, and checked Git status and index. It invoked `git check-ignore --no-index -q -- <path>` for each synthetic path and `git check-ignore --no-index --stdin -z` for the combined list. This left no verification script or fixture files in the repository.
- Used workspace patches for documentation and Git hygiene. One patch wrapper failed to parse an embedded Markdown backtick before the write ran. The corrected patch applied and the final inventory passed.

This task demonstrates requirements engineering for linearization and durable recovery, evidence integrity, permission-aware RAG, and matched experimental design. The next review should independently check AG-R01 and AG-R03 against the deterministic cases before the maintainer considers Design. Separate decisions remain for the proposed research and resource budgets, publication sanitization and license and GitHub authorization.
