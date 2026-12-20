# 01 System architecture

**AG-DESIGN-002 · Proposed · Stage 02.** The [approved scope](../understand/09-scope-and-non-goals.md) and [traceability](09-requirements-traceability.md) govern this design.

## System context

```mermaid
flowchart LR
    Requester[Fixture requester] --> Platform[AgentGuard AI]
    Approver[Separate fixture approver] --> Platform
    Reviewer[Fixture reviewer] --> Platform
    Curator[Maintainer and fixture curator] --> Platform
    Platform --> Store[(Local PostgreSQL)]
    Evaluator[Local fixture evaluator] --> Platform
    Platform -. P1 optional .-> InferGrid[InferGrid]
    RepoSurgeon[RepoSurgeon] -. P1 optional .-> Platform
```

P0 supports synthetic ticket updates for two tenants. An allowed low-risk action records a fixed acknowledgement on a fixture ticket. A queue escalation requires separate approval. A forbidden action produces a policy denial and a scoped reason. The workflow returns a cited answer or an explicit evidence gap independently of the documented tool outcome. Every ticket mutation uses the same executor and transaction path.

## Logical components

```mermaid
flowchart TB
    API[Versioned FastAPI and validation] --> IAM[Identity and tenant authorization]
    IAM --> Runs[Durable run service and orchestration]
    IAM --> Approvals[Human approval service]
    IAM --> Read[Scoped result and audit views]
    Runs --> Retrieval[Authorized retrieval]
    Runs --> Provider[Typed mock provider]
    Runs --> Registry[Fixed tool registry]
    Registry --> Policy[Independent policy]
    Approvals --> Executor[Controlled executor]
    Policy --> Executor
    Executor --> Store[(State, tickets, receipts and audit)]
    Read --> Store
    Retrieval --> Store
    Eval[Fixture regression harness] --> API
    Client[Compact demo client] --> API
```

| Component | P0 responsibility | Later extension |
| --- | --- | --- |
| API, identity, tenant context, authorization | Strict JSON contracts, local fixture credentials, server-selected tenant and scoped capabilities for every action and read | Enterprise authentication is a future design with its own gate |
| Orchestration and provider | Bounded async sequence and checkpoint progression, deterministic mock with no executor capability | P1 local inference, constrained fallback, typed supervisor handoffs and memory |
| Knowledge service | Maintainer imports synthetic text, indexes authorized chunks and propagates provenance | P1 richer ingestion, embeddings and hybrid retrieval. P2 measured reranking and permission-aware caching |
| Registry, policy and approvals | Fixed local schemas and allowlist, deterministic deny/allow/require-approval, separate human decision | P1 approved MCP tool descriptors and controlled scenario additions |
| Executor and PostgreSQL | Admission, fenced attempts, effect commitment, receipt, recovery and audit evidence | P1 read-only replay. External effects require their own contract |
| Evidence and evaluation | Scoped append/read, redacted operational logs, fixed regression fixtures and compact API client | P1 richer evaluation, signed webhooks, OpenTelemetry and dashboard |
| Packaging and monitoring | One native application process, no paid runtime dependencies | P1 optional hosted CI and portable packaging. P2 optional Prometheus/Grafana OSS |

## Deployment topology

```mermaid
flowchart LR
    subgraph Host[Local Windows host]
        Client[Loopback client and fixture runner]
        subgraph App[One Python server process]
            API[FastAPI]
            Worker[One bounded in-process worker]
            API --> Worker
        end
        PG[(Native PostgreSQL on loopback)]
        Client --> API
        API --> PG
        Worker --> PG
    end
```

Run admission and reconciliation share the app process. PostgreSQL owns durable work state. A process interruption loses memory and connections, while committed checkpoints remain recoverable. Keep the application asynchronous at I/O boundaries and use short database transactions. Queue waiting, model work and human approval hold no authorization transaction open. Use the [feasibility gate](07-test-and-resource-strategy.md) before database-dependent Build. Deployment assumes a trusted development host, loopback listeners, and separate database roles. Hosted APIs, paid software, models, brokers and distributed lease infrastructure are absent from the P0 dependency graph.

## Trust boundaries

```mermaid
flowchart LR
    U[Local human client] -->|B1 credential and requests| A[Validated server context]
    subgraph Trusted[Application control plane]
        A --> P[Independent policy and approval]
        P --> X[Restricted executor]
    end
    M[Model, documents and tool results] -->|B2 untrusted data| A
    X -->|B3 role and transaction| D[(PostgreSQL)]
    D -->|B4 filtered projections| U
    E[Approved P1 endpoint] <-->|B5 allowlisted protocol| X
    G[Maintainer controls and retention] -->|B6 privileged change| D
```

## Data flow

```mermaid
flowchart LR
    Request[Support request] --> Run[Run and checkpoint]
    Corpus[Text, sources and grants] --> Authorized[Authorized chunks]
    Run --> Authorized
    Authorized --> Context[Bounded untrusted context]
    Context --> Model[Structured answer and proposal]
    Model --> Valid[Schema and provenance validation]
    Valid --> Decision[Independent policy and approval checks]
    Decision --> Tx[Guarded local transaction]
    Tx --> Evidence[Ticket, receipt and audit linkage]
    Valid --> View[Current-permission result projection]
    Evidence --> View
```

Models supply suggestions and citations. The app sets the tenant, actor, deadlines and allowed tool catalog. Executors accept only validated, durably bound operations and recheck policy. Review clients receive filtered projections. See [security and audit](05-security-and-threat-model.md) and [execution](06-durable-execution-and-recovery.md).

## P0 workflow

```mermaid
flowchart TD
    S[Authenticate and admit support run] --> R[Retrieve allowed text]
    R --> M[Validate mock answer and proposal]
    M --> P{Tool policy}
    P -->|Deny| D[Persist reason and zero dispatch]
    P -->|Needs approval| H[Wait for separate approver]
    H -->|Declined or expired| D
    H -->|Granted| Q[Check current authority and dispatch]
    P -->|Allow| Q
    Q --> C[Guard and commit local effect]
    C --> Z{Authoritative outcome known}
    Z -->|Yes| V[Serve scoped result and evidence]
    Z -->|No| W[Preserve uncertainty and reconcile]
    W --> Z
```

## Future portfolio interfaces

Both P1 adapters default off. Disablement must leave startup, regression and the P0 workflow operational. A per-integration configuration supplies explicit endpoint, supported major version, approved tenant/scopes, limits and service credential reference. Reject unsupported majors, validate strict negotiated schemas and use versioned compatibility fixtures. Within a major, changes must preserve required fields and semantics. Advertise deprecation before removing any supported major. Timeouts, version errors and denied requests produce scoped diagnostic metadata without raw payloads. [Approved integration requirements](../understand/16-integration-requirements.md)

| Interface | Proposed v1 request and response | Authority and failures |
| --- | --- | --- |
| AgentGuard → InferGrid model adapter | Model request carries opaque tenant reference, correlation ID, authorized minimal context, capability, schema ID, deadline and usage ceiling. Response carries typed structured content, provider metadata, usage or unavailable marker, and categorized error | Authenticate the configured service peer and scope credentials for inference only. Never transfer approval, bootstrap secrets or unnecessary source data. Treat results as untrusted. Eligible availability errors may use an approved provider fallback inside the remaining budget |
| RepoSurgeon → AgentGuard governance adapter | Versioned job submit/read with external job ID, bounded project reference, capability IDs and typed proposed actions. Return AgentGuard run ID, scoped decision, operation outcome and permitted receipts. Same scoped job ID and same body return the current authorized representation, while conflicting reuse returns 409 | Authenticate the caller as a scoped service, map tenant and delegated human requester via server configuration, and require real in-platform human approval where applicable. External claims cannot supply authority or receipts. Reject unsupported actions, endpoints and expired jobs. External repository effects need separate contracts and review |
| RepoSurgeon → InferGrid | Separate project-owned inference interface or AgentGuard provider adapter when AgentGuard owns the run. Optional opaque correlation only | No inferred rights over repositories or tool execution. Keep repository content under approved data boundaries |
