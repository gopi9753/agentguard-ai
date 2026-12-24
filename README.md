# AgentGuard AI

AgentGuard AI is an enterprise-oriented platform under development for governing AI agent execution. The project is in **Stage 03 — Build**. The database-independent Python components cover identity, bindings, logical execution state, a typed provider with an offline deterministic mock, independent policy evaluation, and v1 support workflow orchestration through the pre-dispatch boundary. The end-to-end support application is **NOT IMPLEMENTED**. The target is an independently runnable open-source release for a global audience.

The approved MVP scope covers one synthetic customer-support request from authorized knowledge retrieval to a structured tool proposal, independent policy decision, bounded simulated execution and persisted audit evidence. The workflow validates supplied evidence and provider output, then returns a cited answer or evidence gap, a pre-dispatch rejection, a request for approval, an eligible execution handoff, or a typed failure. The implemented action is `ticket.acknowledge@1`. Approval-required behavior uses a synthetic rule in unit tests. Execution eligibility requires a separate guarded authority recheck before dispatch and commitment. End-to-end runtime verification and research experiments are **NOT RUN**.

The database-independent retrieval foundation selects up to five units from ranked keyword matches supplied as eligible for a specific query. It preserves source references and applies stable ties and the existing context limits. Synthetic tests exercise the workflow's cited and `insufficient_evidence` outcomes. Keyword query processing, matching, scoring and authorization are planned for the gated PostgreSQL adapter. [Retrieval evidence](docs/evidence/stage-03-build-retrieval.md)

| Topic | Starting point |
| --- | --- |
| Product and scope | [Problem](docs/understand/01-problem-statement.md), [vision](docs/understand/02-product-vision.md), [MVP and release boundaries](docs/understand/09-scope-and-non-goals.md) |
| Requirements and verification | [Product requirements](docs/understand/06-product-requirements.md), [functional requirements](docs/understand/07-functional-requirements.md), [quality requirements](docs/understand/08-nonfunctional-requirements.md), [acceptance criteria](docs/understand/11-acceptance-criteria.md) |
| Design candidate | [System architecture](docs/design/01-system-architecture.md), [requirements and test mapping](docs/design/09-requirements-traceability.md), [architecture decisions](docs/design/10-architecture-decisions.md), [Design evidence](docs/evidence/stage-02-design.md) |
| Build | [Build entry and Design closure](docs/evidence/stage-03-build-entry.md), [Python foundation evidence](docs/evidence/stage-03-build-foundation.md), [typed provider evidence](docs/evidence/stage-03-build-provider.md), [policy evaluator evidence](docs/evidence/stage-03-build-policy.md), [workflow evidence](docs/evidence/stage-03-build-workflow.md), [implementation sequence](docs/planning/implementation-backlog.md#database-independent-build-sequence), [stage gates](docs/planning/lifecycle-stage-gates.md) |
| Delivery and research | [55-day planning estimate](docs/planning/roadmap-55-days.md), [research protocol](research/research-protocol.md), [evidence pack](docs/evidence/README.md) |
| Project governance | [Engineering instructions](AGENTS.md), [security](SECURITY.md), [contributing](CONTRIBUTING.md), [changelog](CHANGELOG.md) |

Madhamsetty Gopichand maintains AgentGuard AI. The maintainer approved Apache License 2.0 for original project materials the maintainer has the rights to license. Third-party materials retain their own terms. [Apache 2.0 license](LICENSE)

The Understand-stage review passed, and the reviewed discovery package was published at commit `2497d83`. The maintainer closed Design and approved local Build work in AG-BUILD-001. [Design entry record](docs/evidence/stage-02-design-entry.md) · [Build entry record](docs/evidence/stage-03-build-entry.md)

Database-dependent implementation is **BLOCKED** until the separately authorized PostgreSQL feasibility rehearsal records AC-035 **PASS**. The rehearsal is deferred and remains required. Its status is **NOT RUN**. [Resource and verification strategy](docs/design/07-test-and-resource-strategy.md#ac-035-authorization-and-measured-rehearsal)

## Run the unit tests

From the repository root in PowerShell with Python 3.12, run the standard-library suite directly from `src`. It requires no package installation or service startup.

```powershell
python -B -c "import runpy, sys; sys.path.insert(0, 'src'); runpy.run_module('unittest', run_name='__main__')" discover -s tests/unit -v
```
