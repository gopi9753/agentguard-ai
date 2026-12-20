# Stage 02 consolidated Design evidence

| Field | Record |
| --- | --- |
| Task and date | AG-DESIGN-002 · 2026-12-19 · local Windows, managed workspace-write |
| Objective and prompt | Consolidate the approved synthetic support workflow into a reviewable architecture, data and API design, security and recovery invariants, testing and research plans. Preserve baseline scope and lifecycle restrictions |
| Actual model and reasoning effort | **NOT VERIFIED**. The initial maintainer configuration in AGENTS.md is historical configuration |
| Human review | AG-DESIGN-001 authorized Design entry. Independent Design review and maintainer gate decision pending |
| Related Git commit | Base `2497d83fa9ab9c8ea2d9256ee993df768edaf702`. This task has no commit |
| Implementation status | Application **NOT IMPLEMENTED**, runtime verification, AC-035 and experiments **NOT RUN**, Build **BLOCKED** pending authorization and applicable gates |

## Deliverables and decisions

1. [System architecture](../design/01-system-architecture.md) · modular monolith, trust/data flow, scope and optional portfolio adapters.
2. [Domain and PostgreSQL data model](../design/02-domain-and-data-model.md) · typed ports, tenant FKs, RLS, scopes and migrations design.
3. [API and identity contracts](../design/03-api-and-identity-contracts.md) · versioned schemas, fixture identities, bounded keys and scoped reads.
4. [Agent, RAG and MCP](../design/04-agent-rag-mcp-design.md) · deterministic provider, current source permissions across artifacts and staged tool integrations.
5. [Security, threat model and audit](../design/05-security-and-threat-model.md) · STRIDE and AI threats, AG-R01 ordering, redaction and integrity.
6. [Durable execution](../design/06-durable-execution-and-recovery.md) · AG-R03 outcomes, capacity fencing and receipt reconciliation.
7. [Test and resource strategy](../design/07-test-and-resource-strategy.md) · event-controlled tests and mandatory AC-035.
8. [Research evaluation](../design/08-research-evaluation-architecture.md) · isolated paired arms and binary per-opportunity scoring.
9. [Requirements traceability](../design/09-requirements-traceability.md) · 35 design and acceptance mappings.
10. [Architecture decisions](../design/10-architecture-decisions.md) · alternatives, trade-offs, verification and open decisions.

This evidence record was added. Updated the [README](../../README.md), [evidence index](README.md), [changelog](../../CHANGELOG.md), [contributing](../../CONTRIBUTING.md), [security](../../SECURITY.md) and [stage gates](../planning/lifecycle-stage-gates.md) for the current review state. Design entry evidence remains a historical snapshot.

## Baseline and resource observations

The working directory and Git root matched the authorized project. Branch `main` tracked `origin/main` with ahead/behind `0 0` at the recorded HEAD. Verified 37 files before editing, six preexisting unstaged modifications and one untracked Markdown entry record, and zero staged changes.

```text
AGENTS.md SHA-256
188DC08D25C6A284A8CFB8F28974B25D260BD44DFDE9177792134049F3D6EDC4
docs/planning/roadmap-55-days.md SHA-256
17B87B5C7706F4EF344D5AF9951CD0D062AFF89DB2B9C5126102E14E2F6E8470
```

RAM 7.342 GiB visible with 0.760 GiB available at the snapshot, below the 2 GiB approved rehearsal start threshold. AMD Ryzen 5 5600H, 12 logical CPUs, GTX 1650 with 4096 MiB total and 3935 MiB free. C: 14.220 GiB free and D: 239.375 GiB free. Python 3.12.10 and Git 2.55.0.windows.3. PostgreSQL executables and Mermaid CLI were absent from PATH, and the conventional PostgreSQL directory was absent. CIM and Service Control Manager access was unavailable. Windows API and registry provided the RAM and CPU observations. PostgreSQL service presence and candidate versions, drivers and measured coexistence remain unverified.

## Documentation verification

| Check | Result | Observed evidence |
| --- | --- | --- |
| Repository baseline and workflow boundary | PASS | Authorized root, 37 initial files, expected HEAD and clean index. Final inventory 48 files, including 45 Markdown. Git shows eight tracked changes and 12 untracked Markdown files across Design entry and this task. No application files or dependency changes |
| Immutable inputs and historical evidence | PASS | AGENTS.md and roadmap match the SHA-256 values recorded above. All 28 tracked files outside the final modified set byte-match their HEAD blobs, including prior tracked evidence, scope and approved requirements, backlog and research protocol. This task left the untracked Design entry record in place without editing it |
| Traceability and priorities | PASS | All 24 functional and 11 nonfunctional requirements map reciprocally to 35 acceptance criteria and 35 planned tests. P0 19, P1 13, P2 3 |
| Local Markdown, examples and whitespace | PASS | 307 repository-local link occurrences resolved. Thirty external links outside the local-link check. Three JSON examples parsed. Git tracked diff checks and direct UTF-8/whitespace inspection passed |
| Mermaid | PASS for structural inspection | Seven flowcharts, one ER diagram and eight sequence diagrams. Checked fence and control-block structure, participants and logical flows. Rendering **NOT RUN**, Mermaid CLI unavailable |
| Control and scope review | PASS for documented coverage | Cross-read approval ordering, receipt fencing, historical permissions, immutable evidence, paired study, release/prerequisite boundaries and opt-in integrations against approved inputs. This check establishes documentation coverage. The physical commit-before-expiry gap, if required, and runtime invariants remain for independent review |
| Application, compatibility, resource rehearsal and experiments | NOT RUN | No runtime tests, dependencies, services, benchmarks or research execution. Initial free RAM snapshot is below the minimum AC-035 start threshold |
| Design exit and Build | BLOCKED | Independent Design review and maintainer disposition pending. Applicable PostgreSQL feasibility evidence remains mandatory |

## Review conditions

- **AG-R01.** Confirm the guarded logical commitment semantics with the same transaction and tenant gate for effect and authority changes. Physical WAL durability can follow the clock sample. A physical commit-before-expiry invariant is a blocking design gap under this mechanism. Review the trusted-clock assumption and clock health behavior before Build and exercise PostgreSQL ordering cases later.
- **AG-R03 and audit.** Review the database-enforced fence, durable capacity, missing-receipt versus fenced-no-effect distinction and immutable repair from authoritative evidence. The fault envelope and repair need database evidence in an approved later stage.
- **AC-035.** Authorization, higher idle headroom, compatible native software and a measured PASS are required before database-dependent Build. Reconfirm during release verification.
- **Research.** Independent fixture ground truth, frozen protocol and scoring, and separate authorization are required before held-out runs.
- The architecture uses only local software paths for P0, targeting INR 0 additional software spend. Platform or cost feasibility claims require actual verification. The design exercises transactional concurrency, tenant authorization, durable recovery, least privilege and paired experimental design.

## Commands and source verification

- Used `Get-Content -Raw` and `Get-Content -Encoding UTF8 -LiteralPath` for the attached brief, full AGENTS.md and approved project records. Used `rg --files --hidden -g '!.git/**'` and `git ls-files --cached --others --exclude-standard` for baseline inventory.
- Used `Get-Location`, `git rev-parse --show-toplevel HEAD`, `git status --short --branch`, `git rev-list --left-right --count HEAD...origin/main`, `git diff --name-status`, `git diff --cached --exit-code` and `Get-FileHash -Algorithm SHA256` for repository, index and immutable file checks.
- Used `Get-CimInstance`, `Get-PSDrive`, `nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv`, `python --version`, `git --version`, `Get-Command`, `Get-ChildItem`, `Test-Path`, `Get-Service` and read-only service registry lookup for environment observations. Fixed restricted CIM access with `GlobalMemoryStatusEx` via Python standard library and `Get-ItemPropertyValue` for CPU name.
- Reviewed authoritative behavior for the relevant PostgreSQL, MCP, FastAPI/Pydantic, driver, ORM, migrations, telemetry and Mermaid topics. Selected package pins remain subject to authorized compatibility verification. Links are in the design documents.
- Used Python standard library via `python -` to cross-check Git inventory, immutable inputs, `git cat-file blob` byte comparisons, strict UTF-8, local links, requirement/acceptance/test mappings, JSON and Mermaid structure. Used `git diff --check` with CRLF allowed for AGENTS.md separately, and `git --no-optional-locks status --short --branch --untracked-files=all`. The checker left no source or generated files.
- Wrote documentation with PowerShell .NET UTF-8 file writes and workspace patches. No application code or SQL migrations were created, no packages were installed, and no models were downloaded. No service/container was started, no benchmark or experiment was executed, and no external resources or Git staging/commits/pushes were performed.
