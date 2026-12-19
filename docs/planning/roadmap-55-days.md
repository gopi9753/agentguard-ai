# 55-day roadmap

The 55 days are planning units and include contingency. Stage starts depend on maintainer approval, available time, hardware and evidence. If a P0 control or reproducibility requirement fails, revise the estimate. The [stage gates](lifecycle-stage-gates.md) govern advancement.

| Days | Stage and milestone | Dependency and deliverable | Learning, research and security evidence | Proposed Git milestone |
| --- | --- | --- | --- | --- |
| 1–4 (4) | Understand. Discovery package ready for review. | Verify project, agree target workflow and priorities, document constraints and market hypotheses, and complete independent rereview before seeking stage approval. | Requirements traceability, resource snapshot, research protocol and risk register. | `docs: capture understand-stage scope and evidence` |
| 5–11 (7) | Design. Approve boundaries and contracts. | Understand approval. Produce API/schema, data/state and policy transition design, release setup plan and dependency compatibility review. | Learn state-machine and database invariants. Document data flows, STRIDE and AI-specific threats, freeze fixture structure and begin literature screening. | `docs: define execution and security architecture` |
| 12–29 (18) | Build. Deliver an end-to-end local slice. | Design approval. Obtain the measured PostgreSQL feasibility pass before database-dependent work, then deliver state/runtime, retrieval/simulator, policy/approvals, audit evidence and regressions. | Apply async Python, SQL, typed contracts, RAG, policy and retries. Build development fixtures, record hooks and verify high-risk negative paths incrementally. | `feat: deliver governed synthetic support flow` |
| 30–35 (6) | Test. Reproduce the fixture results. | Build approval. Run P0 planned tests and preparation checks for controlled primary research. | Validate auth, tenant, approval integrity, durable effects, redaction, restart and offline demo. Run primary mock study only if its protocol and suite are ready. | `test: verify workflow security and recovery` |
| 36–40 (5) | Debug. Resolve or triage failures. | Test approval. Fix defects, rerun regressions and document known limitations. | Practice failure analysis and threat regression. Keep held-out results immutable under versioned reruns and label any exploratory tuning. | `fix: address release-blocking verification failures` |
| 41–44 (4) | Review. Decide release readiness. | Debug approval. Review requirements, source and security evidence, dataset provenance, licensing and release docs. | Reproduce key checks, summarize mock study or status, and review costs and high-risk findings. | `docs: assemble reproducible release evidence` |
| 45–48 (4) | Deploy. Prepare and, if approved, publish a runnable release. | Review approval and separate publication authorization. Verify clean local setup, release artifacts and a synthetic demo. | Assess repeatability, resource use and published evidence redaction. | `chore: prepare initial release artifacts` |
| 49–51 (3) | Automate. Make release verification repeatable. | Deploy approval. Consolidate local verification automation and optionally trial hosted CI only if authorized and quota-compatible. | Learn CI failure reporting and artifact handling. Review follow-on research and consented pilot readiness. | `ci: automate reproducible local verification` |
| 52–55 (4) | Contingency. Use within the stage that needs it. | Covers review latency, hardware constraints, dependency issues or security fixes. Extend estimate if required. | Repeat affected controls and gather performance evidence only after readiness. | Milestone belongs to affected stage. |

Git subjects are proposed checkpoints and require maintainer authorization to commit. P1/P2 are follow-on candidates outside the P0 delivery estimate. Hosted CI, local model inference and containerized packaging have their own resource and approval dependencies. [Backlog](implementation-backlog.md)

## SCALE mapping

| SCALE | Planned outcome and evidence |
| --- | --- |
| S — Setup | Verify environment, discover workflows, scope requirements, and prepare architecture and security foundations at Understand and Design gates. |
| C — Creation | Deliver a working local MVP with an agent, API and RAG. Provide an API review surface first and plan the administrative dashboard for P1. |
| A — Automation | Standardize controlled workflows, test orchestration and automate repeatable checks across Build, Test and Automate. Expand multi-agent workflows and hosted CI when justified and approved. |
| L — Launch | Make a reproducible local release and synthetic technical demo, with sanitized documents and authorized public GitHub publication. |
| E — Earning | Validate customer pain, pilot evidence and measured review effort. Consider commercialization and career opportunities after evidence exists. [Discovery plan](../understand/15-market-validation-plan.md) |
