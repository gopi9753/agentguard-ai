# Implementation backlog

The maintainer authorized local Build work in AG-BUILD-001. This sequence orders the approved work under the current database gate. See [acceptance criteria](../understand/11-acceptance-criteria.md) for the planned tests and [stage gates](lifecycle-stage-gates.md) for entry and exit evidence.

## Database-independent Build sequence

Use offline synthetic fixtures and the approved P0 contracts. Keep database, network and tool side effects outside these units.

1. The Python foundation and unit tests for tenant and actor identities, ticket and operation identity, run phases and tool outcomes, fixed acknowledgment action and approval binding structure are in AG-BUILD-002. The exact escalation parameter schema and allowed fixture queue values still require maintainer review before implementing the escalation binding. [Foundation evidence](../evidence/stage-03-build-foundation.md) · [Domain model](../design/02-domain-and-data-model.md#domain-contracts) · [Transition contract](../design/06-durable-execution-and-recovery.md#authoritative-state-and-transitions)
2. AG-BUILD-003 implements the typed provider port, deterministic mock, and candidate validation. Offline unit tests exercise repeatability, bounded synthetic context and rejection of malformed output at the provider boundary. AC-003/T-003 remains planned for the assembled runtime. [Provider evidence](../evidence/stage-03-build-provider.md) · [Runtime contract](../design/04-agent-rag-mcp-design.md#runtime)
3. AG-BUILD-004 implements pure evaluation of bound acknowledgment proposals against a tenant-scoped policy and supplied authority. Unit tests exercise explicit allow, deny by default, synthetic require-approval, missing authority and inert model claims. Commitment-time rechecks, the trusted database clock and approval consumption belong to the later executor transaction. AC-005–007/T-005–007 and AC-026/T-026 remain planned. [Policy evaluator evidence](../evidence/stage-03-build-policy.md) · [Policy and approval contract](../design/05-security-and-threat-model.md#ag-r01-authorization-ordering)
4. AG-BUILD-005 assembles v1 request/result contracts around the typed provider and policy. Offline orchestration tests use synthetic retrieval and authority to exercise cited no-action, abstention, pre-dispatch rejection, approval binding and eligible execution handoff. AC-002/T-002 and AC-008/T-008 remain planned. [Workflow evidence](../evidence/stage-03-build-workflow.md) · [API schemas](../design/03-api-and-identity-contracts.md#schemas-and-synthetic-examples)
5. AG-BUILD-005 maps the workflow component tests to portions of the planned acceptance checks. The [traceability matrix](../design/09-requirements-traceability.md) retains the full checks for API contracts, transactions, authority ordering, tenant isolation, recovery and audit integrity.
6. AG-BUILD-006A adds pure evidence selection from caller-supplied eligible keyword matches, with stable ties, size limits, exact provenance and synthetic workflow checks. Query processing, matching and scoring belong to the planned PostgreSQL text search. The maintainer reported available RAM below the AC-035 starting threshold. The rehearsal in row 0 is deferred and remains required with status **NOT RUN**. [Retrieval evidence](../evidence/stage-03-build-retrieval.md)

## Gated persistence work and later scope

Obtain separate rehearsal authorization and pass AC-035 before implementing the PostgreSQL-backed parts of rows 1–6. Reuse the database-independent contracts and work through the existing dependency order below.

| Order | Priority and deliverable | Requirements | Dependency and completion evidence |
| --- | --- | --- | --- |
| 0 | P0. Measured database feasibility gate. | NFR-011 | Separately authorized native PostgreSQL and Python compatibility and coexistence rehearsal within the resource budget. Record AC-035 before database-dependent Build and reconfirm at release. |
| 1 | P0. Versioned API, local identities and tenant boundary. | FR-001, FR-002, NFR-001, NFR-008 | Approved Design, identity and schema decisions. Auth, invalid-input and tenancy tests. |
| 2 | P0. PostgreSQL state, checkpoint transitions and typed deterministic runtime. | FR-003, FR-008, NFR-004, NFR-005 | Feasibility gate and approved transition invariants. Verify durable receipts, delayed acknowledgment, duplicate submission, retry only after confirmed no effect, uncertainty and capacity recovery. |
| 3 | P0. Authorized textual RAG and fixed simulated tools. | FR-004, FR-005 | Context and tenant rules. Validate citation and simulator schemas and test historical result access after same-tenant source revocation. |
| 4 | P0. Independent policy, separate human approval and authorization at commitment. | FR-006, FR-007, NFR-002 | Durable state and simulator interface. Deterministically verify revocation and policy ordering, expiry, invalid and self-issued approvals, competing resumes and one durable effect/consumption. Coordinate with row 5 before enabling successful commitments. |
| 5 | P0. Durable audit evidence and local review client. | FR-009, NFR-003, NFR-006 | Verify writers and IDs, receipt linkage, retention, restricted modifications/deletions, persistence failure and scoped redacted review. |
| 6 | P0. Frozen regression fixtures, clean offline run and release guide. | FR-010, NFR-007 | End-to-end flow, PostgreSQL release suite and maintainer review. Prepare frozen fixture candidates for the separate three-arm study in the [research protocol](../../research/research-protocol.md). |
| 7 | P1. Local provider, supervisor and read-only replay. | FR-011, FR-012, FR-013 | Stable contracts, resource and licensing review, bounded workflows, and replay authorization with revoked source access. |
| 8 | P1. Richer retrieval, labels and evaluation. | FR-014, FR-015 | Existing corpus and permissions. Index and ablation evaluation with fixed retrieval and groundedness scoring rules. |
| 9 | P1. MCP, webhooks and opt-in integrations. | FR-016, FR-017, FR-022 | MCP version review, transport rules and integration contract fixtures. |
| 10 | P1. Telemetry, dashboard, controlled scenarios and repeatable packaging. | FR-018, FR-019, FR-020, FR-021, NFR-009 | Local P0 acceptance, approved resource budget and defined workflows. |
| 11 | P2. Reranking, Redis-compatible caching and optional metrics stack. | FR-023, FR-024, NFR-010 | Baseline measurements, clean fallback and justified gains under capacity constraints. |

Security and quality criteria apply to every affected slice. Reassess complexity and RAM footprint before adding services. Raise an explicit trade-off to the maintainer before deferring a committed requirement.
