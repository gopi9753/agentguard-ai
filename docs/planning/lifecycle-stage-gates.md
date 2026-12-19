# Lifecycle stage gates

Stages proceed in the order below. Maintainer approval of each exit and transition is explicit. Enter a subsequent stage only after approval and record the stage, date, approver, evidence, deferred scope and reconsideration conditions. Discovery approval authorizes discovery work only. Commits and public or external actions require the relevant separate authorization.

| Stage | Entry | Exit evidence required for maintainer review |
| --- | --- | --- |
| Understand | Task authorized for discovery. | Verified workspace and document inventory, coherent traceability, priorities, research feasibility, constraints, open decisions and focused rereview of AG-R01 and AG-R03. The reported findings are resolved at the requirements level. [Rereview outcome and maintainer decisions](../evidence/stage-01-publication-preparation.md) |
| Design | Understand exit approved explicitly. | Versioned API and policy contracts, state and authorization commitment invariants, data flows and STRIDE/AI threat models, roles, failure and test strategy, pinned-candidate review and the resource gate rehearsal plan. Select persistence and concurrency mechanisms in this stage. |
| Build | Design approved. Database-dependent P0 implementation also requires a measured feasibility PASS under AC-035. | Complete local P0 workflow and demonstrable authorization, persistence and review under synthetic fixtures, with incremental tests and documented limitations. |
| Test | Build approved. | Recorded P0 checks and release smoke results, including PostgreSQL concurrency, transactions, isolation and recovery. Negative security and fault evidence. Failed and blocked checks have artifacts and owners. |
| Debug | Test approved with failure triage. | Reproduced and resolved release blockers, regressed fixes, residual risks documented. |
| Review | Debug approved. | Reviewed P0 test evidence, release artifact checklist, zero unresolved high/critical release findings, dataset review and approved residual risks. A public candidate also requires AG-R07 sanitization and maintainer license approval under AG-R08. |
| Deploy | Review approved. Public GitHub publication also requires a maintainer decision and separate explicit authorization. | Clean runnable artifact, documented configuration and rollback or removal steps, local execution evidence and release provenance. |
| Automate | Deploy approved. | Repeatable regression and release verification using local tools, hosted fallback plan and recorded ownership. |

At any later gate, product or research claims must be supported by measured evidence with known limits. P0 release criteria are the [scope](../understand/09-scope-and-non-goals.md) and [acceptance checks](../understand/11-acceptance-criteria.md). The approved stage remains Understand pending explicit authorization to enter Design.

E-01 held-out execution requires the finalized three-arm protocol, frozen fixtures and analysis rules, and authorization at the applicable later stage. [Research protocol](../../research/research-protocol.md)
