# Understand-stage evidence

| Field | Record |
| --- | --- |
| Task | AG-UNDERSTAND-001 |
| Lifecycle stage | 01 — Understand |
| Objective | Establish a bounded, testable product discovery foundation for AgentGuard AI. |
| Prompt summary | Verify AGENTS.md and the workspace, specify product and engineering scope, prioritize an MVP, plan SCALE delivery and research, and verify 32 documentation and repository-hygiene deliverables. |
| Model and reasoning settings | GPT-6.2 Sol and High are maintainer-reported. Actual runtime model selection and reasoning effort are **NOT VERIFIED**. |
| Settings rationale | The maintainer specified a high-reasoning configuration. Its fit for a discovery task is the cross-checking required across security controls, priorities, research hypotheses and verification. |
| Execution environment and approval | Local Windows is maintainer-reported and the OS was observed. Ask for approval is maintainer-reported. The session exposed a managed workspace-write policy. The named UI approval setting is **NOT VERIFIED**. |
| Human approval status | Understand task authorized. Artifact review, Design authorization, license selection and any publication remain pending. |
| Related Git commit | None. The repository began with an unborn `main` branch. |

## Decisions and trade-offs

- Customer support is the proposed P0 example. Business operations follows at P1 so the first release can exercise one complete flow and its failure and denial paths.
- P0 uses mock inference, authorized keyword RAG, PostgreSQL state and registered local tools. Actual local inference, vector retrieval, MCP, container packaging and a React/TypeScript dashboard follow in P1. This reduces resource and integration dependencies while retaining the product direction.
- A native local verification path is the default proposal. Engine-dependent packaging and hosted CI depend on later checks. Deployment implies a reproducible release and separately authorized publication.
- The primary research study uses confined synthetic effects and scripted proposals. A live-model comparison could study proposal variability and requires an approved, capacity-checked separate study.
- Apache 2.0 is a recommendation pending ownership and license review. [Recommendation](../../CONTRIBUTING.md)

## Action and file record

Read repository instructions and metadata, checked tool versions and hardware with read-only calls, and consulted public Apache, OWASP and official MCP references. Authored the 32 requested files using workspace patches and verified the repository and documents with the commands described in the [verification report](verification-report.md). The environment commands and fallback are recorded in the [environment summary](environment-summary.md).

| Group | Files created |
| --- | --- |
| Root | [README.md](../../README.md), [.gitignore](../../.gitignore), [.gitattributes](../../.gitattributes), [SECURITY.md](../../SECURITY.md), [CONTRIBUTING.md](../../CONTRIBUTING.md), [CHANGELOG.md](../../CHANGELOG.md) |
| Understand | [Problem](../understand/01-problem-statement.md), [vision](../understand/02-product-vision.md), [users](../understand/03-target-users.md), [personas](../understand/04-user-personas.md), [use cases](../understand/05-use-cases.md), [product requirements](../understand/06-product-requirements.md), [functional requirements](../understand/07-functional-requirements.md), [nonfunctional requirements](../understand/08-nonfunctional-requirements.md), [scope](../understand/09-scope-and-non-goals.md), [metrics](../understand/10-success-metrics.md), [acceptance](../understand/11-acceptance-criteria.md), [technical constraints](../understand/12-technical-constraints.md), [risks](../understand/13-risk-register.md), [assumptions](../understand/14-assumptions-and-open-questions.md), [market validation](../understand/15-market-validation-plan.md), [integration requirements](../understand/16-integration-requirements.md) |
| Planning | [Roadmap](../planning/roadmap-55-days.md), [backlog](../planning/implementation-backlog.md), [stage gates](../planning/lifecycle-stage-gates.md), [zero-cost strategy](../planning/zero-cost-strategy.md) |
| Research | [Research protocol](../../research/research-protocol.md), [literature review plan](../../research/literature-review-plan.md) |
| Evidence | [Index](README.md), [stage record](stage-01-understand.md), [environment](environment-summary.md), [verification](verification-report.md) |

No pre-existing project file was modified. Application implementation, runtime tests, experiments and market validation are future work. Docker Engine and WSL instance operation were not tested. Design questions include local database setup, approval role details, threat-model review and later model feasibility. [Assumptions and questions](../understand/14-assumptions-and-open-questions.md)

Learning demonstrated in discovery includes requirements engineering, tenant and approval threat analysis, state transition invariants, typed interfaces, reproducible experiments and metric design. The task generated no empirical research or security assurance claims.
