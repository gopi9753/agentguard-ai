# MVP scope and non-goals

## P0 — Initial working release

Use one synthetic customer-support flow with two fixture tenants and requester, approver and reviewer roles. A versioned API accepts the request. A deterministic agent retrieves authorized text and proposes a schema-checked local tool action. Independent policy explicitly allows low-risk actions, denies unauthorized actions, or pauses sensitive actions for a separate authorized human. The scoped execution identity applies current authority at simulated commitment. A bounded executor persists checkpoints, approval consumption when required, the effect receipt and linked audit evidence. It reconciles uncertain outcomes before retry. An authorized reviewer can inspect the audit trail and historical content within current source permissions. Regression fixtures include unauthorized proposals and competing resumes.

Use a compact API-driven demonstration, PostgreSQL for durable state and keyword retrieval over a small authorized corpus. Database-dependent construction requires a measured resource feasibility pass. PostgreSQL remains required for relevant release tests. Persisting checkpoints covers a narrow, testable restart envelope for local simulated effects. Begin with deterministic providers. Evaluate actual local models separately after approval and resource checks. [Functional requirements](07-functional-requirements.md) · [Acceptance criteria](11-acceptance-criteria.md)

## P1 — Advanced capabilities after the MVP

Extend planning to bounded multi-agent supervision and scoped memory. Add approved local inference and fallback, read-only replay, richer and hybrid vector retrieval, the MCP adapter, signed webhooks, OpenTelemetry, the administrative dashboard, controlled workflows, optional hosted CI and portable container packaging, and versioned portfolio interfaces. Each later capability inherits core security gates.

## P2 — Optional extensions

Consider reranking, Redis-compatible caching and an optional metrics stack when measurements justify their operational cost. Keep the standalone path viable without them.

## Non-goals

- Production deployment, arbitrary external MCP servers, autonomous actions on external systems and executing hostile arbitrary code are outside the initial release.
- Multi-region operation, regulated-data assurance, formal compliance certification and universal model support are outside this plan.
- InferGrid AI and RepoSurgeon AI remain separate projects. Their adapters are optional follow-on work.
- This stage delivers specifications and evidence for maintainer review. Application build work begins only after the applicable gates.

Insufficient hardware or an unavailable dependency triggers scope review or a delay to the P0 release. Deferring an already accepted requirement needs maintainer approval. [Constraints](12-technical-constraints.md) · [Stage gates](../planning/lifecycle-stage-gates.md)
