# Implementation backlog

Work is proposed. The maintainer approves Design before selecting contracts and approves Build before implementation. See [acceptance criteria](../understand/11-acceptance-criteria.md) for the planned tests and [stage gates](lifecycle-stage-gates.md) for entry and exit evidence.

| Order | Priority and deliverable | Requirements | Dependency and completion evidence |
| --- | --- | --- | --- |
| 0 | P0. Measured database feasibility gate. | NFR-011 | Authorized later-stage native PostgreSQL and Python compatibility and coexistence rehearsal within the resource budget. Record AC-035 before database-dependent Build and reconfirm at release. |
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
