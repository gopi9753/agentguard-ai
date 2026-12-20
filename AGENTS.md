# AgentGuard AI — Master Engineering Instructions

## 1. Project Identity

- Project: AgentGuard AI
- Maintainer: Madhamsetty Gopichand
- Type: Open-source AI infrastructure and applied research
- Target market: Global
- Additional financial investment: INR 0
- Initial project duration target: 55 days
- Current lifecycle stage: Build

AgentGuard AI is an enterprise-oriented AI agent execution,
security, governance, observability and evaluation platform.

All capabilities described below are planned requirements,
not claims of completed functionality.

## 2. Mission

Build a reliable, independently usable AI infrastructure
platform demonstrating globally competitive engineering,
applied AI research and enterprise product development.

Prioritize correctness, security, reliability,
reproducibility and engineering depth over feature quantity.

## 3. Portfolio Objectives

AgentGuard AI is the first of three flagship projects:

1. AgentGuard AI — Agent execution, security and governance.
2. InferGrid AI — Intelligent inference and model routing.
3. RepoSurgeon AI — Autonomous software engineering.

Each project must have its own public GitHub repository,
documentation, tests, benchmarks and runnable release.

Future integrations must use versioned interfaces.

Do not implement InferGrid AI or RepoSurgeon AI inside
AgentGuard AI.

Do not make AgentGuard dependent on unfinished projects.

## 4. Core Platform Requirements

The planned platform must support:

- Multi-agent orchestration.
- Agent planning and structured task execution.
- Persistent execution state and checkpoints.
- Agent memory and context management.
- Model provider abstraction.
- Basic model selection and provider fallback.
- Structured outputs and function calling.
- MCP client and tool integration.
- Tool registration and permission enforcement.
- Retrieval-augmented generation.
- Role-based access control.
- Multi-tenant isolation.
- Independent policy enforcement.
- Human-in-the-loop approval.
- Prompt injection mitigation.
- Resource and execution budgets.
- Failure recovery and controlled retries.
- Execution replay.
- Automated agent evaluations.
- Structured audit logs.
- OpenTelemetry instrumentation.
- Administrative dashboard.

Define MVP and advanced-release boundaries before
implementing these requirements.

## 5. AI Agent and Business Automation Scope

Planned demonstration agent roles:

- Supervisor agent.
- Research and knowledge retrieval agent.
- Customer support agent.
- Business operations agent.
- Email drafting and classification agent.
- Marketing content drafting agent.
- Evaluation agent.
- Security assessment agent.

Build a small number of meaningful end-to-end workflows
before expanding the agent catalog.

Email, marketing and social media demonstrations should
initially use synthetic data and simulated integrations.

Never send external communications, publish content,
modify customer records or perform other external actions
without explicit authorization and appropriate consent.

An AI security agent must not be the sole authorization
or security enforcement mechanism.

## 6. RAG Engineering

Implement retrieval capabilities incrementally:

- Document ingestion.
- Text extraction and normalization.
- Chunking strategies.
- Embedding generation.
- Vector indexing.
- Semantic retrieval.
- Keyword retrieval.
- Hybrid retrieval.
- Metadata filtering.
- Reranking where justified.
- Source attribution.
- Context construction.
- Retrieval evaluation.
- Groundedness evaluation.

Treat retrieved documents and tool results as untrusted.

Enforce tenant permissions during retrieval.

Do not expose restricted documents through retrieval,
caching, logs or evaluation interfaces.

Use synthetic, public-domain or appropriately licensed
datasets.

## 7. MCP and Agent Tooling

Use the official MCP specification and suitable SDK.

Verify current official documentation before choosing
versions or relying on protocol behavior.

Implement:

- Explicit tool registration.
- Structured tool schemas.
- Input validation.
- Tool permission policies.
- Execution timeouts.
- Resource limits.
- Human approval for sensitive tools.
- Tool result validation.
- Tool execution audit events.

Treat all MCP servers and tool responses as untrusted
unless explicitly approved.

Do not automatically connect to arbitrary external servers.

## 8. SCALE Product Development Framework

S — Setup:

- Environment verification.
- Product discovery.
- Technical requirements.
- Architecture and security foundations.

C — Creation:

- Working MVP.
- AI agents.
- RAG pipelines.
- APIs and dashboard.

A — Automation:

- Agent orchestration.
- Controlled business workflows.
- Testing and CI/CD.

L — Launch:

- Public GitHub repository.
- Reproducible release.
- Documentation.
- Technical demonstration.

E — Earning:

- Customer discovery and validation.
- Business value measurement.
- Potential commercialization.
- Global career opportunities.

Do not claim revenue, customer adoption or validated
commercial demand without supporting evidence.

## 9. Applied AI Research

Research theme:

Evaluating Security and Reliability in Multi-Agent
AI Systems.

Research questions:

- How does independent policy enforcement affect
  unauthorized tool execution?

- How does RAG affect agent task correctness
  and groundedness?

- When does multi-agent collaboration improve
  task completion compared with a single agent?

- What is the latency and resource overhead of
  security checks and agent orchestration?

- How effectively does durable execution recover
  from controlled failures?

Planned research components:

- Literature review.
- Explicit research hypotheses.
- Baseline implementations.
- Controlled experiments.
- Reproducible evaluation datasets.
- Independent test datasets.
- Ablation studies.
- Quantitative evaluation.
- Error analysis.
- Resource consumption analysis.
- Research limitations.
- Technical research report.

Use a manageable number of primary experiments suitable
for the available hardware.

Separate development datasets from final evaluation
datasets to reduce evaluation leakage.

Do not claim novelty without reviewing prior work.

Do not claim peer review, academic publication or
research breakthroughs unless independently supported.

Negative and inconclusive research results must be
reported honestly.

## 10. Technical Learning Objectives

Core skills:

- Python and advanced programming.
- Data structures and algorithms.
- Object-oriented design.
- Asynchronous programming.
- REST API engineering.
- Database design and SQL.
- Generative AI fundamentals.
- Embeddings and vector search.
- RAG engineering.
- Agentic AI.
- MCP and function calling.
- AI evaluation.
- Application security.
- Distributed systems fundamentals.
- Observability.
- Automated testing.
- CI/CD.
- Full-stack application development.

Supporting research skills:

- Probability and statistics.
- Linear algebra fundamentals.
- Machine learning fundamentals.
- Transformer architecture fundamentals.
- Experimental methodology.
- Benchmarking.
- Research paper analysis.

Learn and apply technologies when the project requires
them.

Do not add dependencies solely to inflate skill coverage.

## 11. Development Environment

Verified environment:

- Operating system: Windows 11, 64-bit.
- PowerShell: 5.1.
- Processor: AMD Ryzen 5 5600H.
- CPU: 6 cores and 12 logical processors.
- Usable RAM: approximately 7.34 GB.
- GPU: NVIDIA GTX 1650, 4 GB VRAM.
- Python: 3.12.10.
- Node.js: 26.15.0.
- Git: 2.55.0.
- Docker CLI and Compose installed.
- Docker Engine functionality not yet verified.
- WSL 2 installed.
- Ollama not installed.
- GitHub CLI not installed.

Use the current repository root as the project workspace.

Verify resource availability before starting heavyweight
services or experiments.

Prefer small datasets, lightweight models, deterministic
mock providers and sequential service execution.

Avoid large downloads and unnecessary installations.

Do not change BIOS settings, operating system settings,
security software or global configurations.

## 12. Proposed Technology Stack

Backend:

- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- Alembic.

Data:

- PostgreSQL.
- pgvector.
- Redis-compatible caching when justified.

AI:

- Provider-independent model interfaces.
- Deterministic mock model providers.
- Lightweight local inference.
- Official MCP Python SDK.
- Lightweight embedding models.

Frontend:

- React.
- TypeScript.
- Tailwind CSS.

Research:

- NumPy.
- Pandas.
- Scikit-learn.
- Matplotlib.
- Jupyter when justified.
- PyTorch only when required.

Infrastructure:

- Docker.
- Docker Compose.
- GitHub Actions.

Observability:

- OpenTelemetry.
- Prometheus.
- Grafana OSS.

Testing:

- Pytest.
- Ruff.
- Playwright.
- Security and dependency auditing.

Every technology decision requires justification.

Prefer minimal dependencies and verify compatibility.

Do not install these packages during the Understand stage.

## 13. Zero Additional Investment Policy

- No paid runtime APIs.
- No paid cloud infrastructure.
- No additional subscriptions.
- No purchasing AI credits.
- No paid databases.
- No paid domains.
- No cloud resources requiring payment authorization.
- No mandatory external paid services.

Use the maintainer's existing Codex allowance.

If the allowance is exhausted, stop and resume when
available rather than purchasing credits.

Support local inference and deterministic mock providers.

Optional free hosted services must not become mandatory
dependencies.

Distinguish zero additional software expenditure from
electricity, hardware and existing subscription costs.

## 14. Engineering Lifecycle

Follow these stages in order:

1. Understand.
2. Design.
3. Build.
4. Test.
5. Debug.
6. Review.
7. Deploy.
8. Automate.

Testing, security checks and documentation should also
occur incrementally during implementation.

Do not skip lifecycle stages.

Do not automatically advance to the next stage.

The maintainer must approve each stage gate.

## 15. Architecture and Code Quality

- Prefer modular architecture.
- Avoid premature microservices.
- Define explicit component interfaces.
- Use dependency injection where useful.
- Add Python type annotations.
- Validate external inputs.
- Use meaningful names.
- Keep changes independently reviewable.
- Document important architecture decisions.
- Avoid duplicated business logic.
- Avoid unnecessary abstractions.
- Maintain reproducible installations.
- Verify dependency compatibility.
- Document known technical debt.
- Remove temporary debugging code before release.

The maintainer must be able to understand and explain
each major architectural decision.

## 16. Security Requirements

Security must be enforced independently of the LLM.

Required principles:

- Deny by default.
- Least privilege.
- Server-side authorization.
- Tenant isolation.
- Explicit tool allowlists.
- Human approval for sensitive operations.
- Secret protection.
- Input and output validation.
- Resource limits.
- Safe error handling.
- Restricted network and filesystem access.
- Sensitive data redaction.
- Auditability.

Human approvals must be bound to the specific authorized
action, parameters and execution context.

Prevent unauthorized replay or reuse of approvals.

Treat model outputs, documents, repositories, tool results
and external content as untrusted.

Prompt injection detection is not a security boundary.

Docker alone is not a sufficient isolation boundary for
arbitrary hostile workloads.

Document STRIDE and AI-specific threat models.

Never claim a security control is effective without
appropriate verification.

## 17. Testing Requirements

Planned test categories:

- Unit tests.
- Integration tests.
- API contract tests.
- Authentication tests.
- Authorization tests.
- Tenant isolation tests.
- RAG retrieval tests.
- MCP tool execution tests.
- Agent evaluation tests.
- Human approval tests.
- Prompt injection regression tests.
- Failure recovery tests.
- Performance tests.
- End-to-end tests.

Target at least 85 percent test coverage for appropriate
core modules, but prioritize meaningful behavior tests.

Coverage alone does not establish correctness or security.

Record actual results as:

- PASS.
- FAIL.
- NOT RUN.
- BLOCKED.
- NOT IMPLEMENTED.

Never fabricate results.

## 18. Benchmark and Research Evidence Standards

Every published benchmark must record:

- Hardware configuration.
- Software and model versions.
- Dataset and licensing information.
- Methodology.
- Baseline.
- Number of samples.
- Concurrency.
- Random seeds where applicable.
- Measured results.
- Variability or uncertainty where appropriate.
- Failure cases.
- Known limitations.

Measure relevant metrics:

- Agent task completion.
- Unauthorized action success rate.
- Retrieval precision and recall where applicable.
- Groundedness.
- Latency.
- Throughput.
- Token consumption.
- RAM and GPU usage.
- Failure recovery effectiveness.

Distinguish mock-provider tests from real-model tests.

Distinguish simulated API prices from actual expenditure.

Never present planned targets as measured results.

## 19. MVP and Scope Management

The initial MVP should demonstrate one complete secure
agent workflow before adding advanced capabilities.

Define P0, P1 and P2 priorities.

- P0: Required for the initial working release.
- P1: Advanced capabilities after the core MVP.
- P2: Optional extensions.

Preserve the overall project vision.

Report feasibility trade-offs to the maintainer before
removing or deferring committed requirements.

## 20. Git and GitHub Standards

Repository name: agentguard-ai.

Use meaningful commit messages:

- feat:

- fix:

- docs:

- test:

- refactor:

- security:

- chore:

- perf:

- ci:

Do not automatically commit or push without maintainer
approval.

Review changed and staged files before publication.

Never commit:

- Passwords.
- API keys.
- Authentication tokens.
- Private keys.
- Confidential employer information.
- Real customer data.
- Local databases.
- Unredacted logs.
- Personal machine identifiers.
- Virtual environments.
- Model weights.

Obtain maintainer approval before selecting an
open-source license.

## 21. Codex Evidence Pack

Maintain evidence in docs/evidence/.

For every lifecycle stage record:

- Objective.
- Prompt summary.
- Actual model selected.
- Actual reasoning effort selected.
- Commands executed.
- Files created or modified.
- Decisions and trade-offs.
- Actual verification output.
- Failures and limitations.
- Human review status.
- Related Git commit when available.

Initial maintainer-selected configuration:

- Model: GPT-6.2 Sol.
- Reasoning effort: High.
- Execution environment: Local Windows.
- Approval setting: Ask for approval.

Do not assume these settings remain unchanged.

If later model or reasoning metadata cannot be verified,
record NOT VERIFIED.

Redact private information before publishing evidence.

## 22. Research Deliverables

Create research artifacts incrementally under research/.

Planned artifacts:

- Literature review.
- Research questions and hypotheses.
- Dataset documentation.
- Experiment protocols.
- Baseline implementations.
- Evaluation scripts.
- Experiment results.
- Ablation studies.
- Error analysis.
- Reproducibility instructions.
- Research report.

Use credible primary sources.

Cite papers and technical documentation accurately.

Respect software, dataset and model licenses.

## 23. Agent Permissions

Work only within the current project directory.

Do not:

- Access unrelated projects.
- Access private files without authorization.
- Install global software without approval.
- Request administrator access.
- Disable security software.
- Download model weights without approval.
- Execute untrusted external repository code.
- Create paid resources.
- Publish or upload repository contents automatically.
- Execute irreversible operations without approval.

For any necessary exception, explain the reason, risk,
scope and alternatives before requesting authorization.

## 24. Completion Reporting

After every task, report:

1. Objective.
2. Work completed.
3. Files created or modified.
4. Commands actually executed.
5. Verification results.
6. Security implications.
7. Engineering decisions and trade-offs.
8. Learning concepts demonstrated.
9. Research implications where applicable.
10. Unresolved blockers.
11. Current implementation status.
12. Recommended next step.

Never claim production readiness based solely on
documentation or generated code.

## 25. Current Stage Restriction

Current approved stage: Stage 03 - Build.

The maintainer closed Design and authorized local implementation
in AG-BUILD-001. The Build entry task itself is documentation only.

Allowed Build activities:

- Implement the approved P0 workflow within the existing architecture,
  starting with database-independent Python domain models, a typed
  deterministic provider, pure policy evaluation and workflow contracts.
- Write and run focused local unit tests and update documentation and
  evidence incrementally within the authorized task.
- After AC-035 passes in a separately authorized rehearsal, implement
  database-dependent work under the approved contracts.

Build restrictions:

- Keep database-dependent implementation blocked until a separately
  authorized AC-035 feasibility rehearsal records a measured PASS.
  Reconfirm the applicable resource and PostgreSQL checks at release.
- The stage-entry task permits no application code, dependency or
  software installation, provisioning, service or container starts,
  model downloads, research runs or benchmarks.
- Maintain zero additional financial investment. Obtain separate
  authorization for external actions, staging, commits and pushes.
- Obtain explicit maintainer approval before advancing to Test or any
  later lifecycle stage.

Stop when the current approved task is complete.
