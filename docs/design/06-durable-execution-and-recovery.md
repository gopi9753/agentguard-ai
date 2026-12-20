# 06 Durable execution and recovery

**AG-R03.** A run tracks workflow progress and result availability. Its single logical operation binds the stable key and immutable action. An attempt is one dispatched generation that can advance to the effect boundary only while its fence is active. The receipt is the authority on committed effect. An acknowledgment is a hint that prompts reconciliation. [Approved outcome meanings](../understand/07-functional-requirements.md) · [Commitment ordering](05-security-and-threat-model.md)

## Authoritative state and transitions

Run phases are `queued, processing, awaiting_approval, executing, reconciling, finished, audit_incomplete`. Logical operation states are `unbound, ready, active, unresolved, retryable, no_action, rejected, no_effect, failed_no_effect, committed`. Attempt states are `active, unresolved, fenced, failed_no_effect, committed`. Before dispatch there is no attempt. An approval wait uses a bound `ready` operation. `Unresolved` keeps the current generation eligible to commit subject to the final guard. A durable fence changes the generation or closes commit eligibility under the same locks used by the effect path. A retry creates a new attempt for the original immutable logical action and never overwrites prior outcomes.

The `run.slot` is the single durable active reservation across tenants. A run may be admitted without owning it. A no-action run projects `no_action_proposed` as its reason with no tool outcome. At most four nonterminal admissions and two approval waits per tenant are proposed. The pickup deadline is 30 seconds from admission. The overall workflow deadline is 15 minutes and also caps approval wait and retries. Five seconds after dispatch is an acknowledgment wait threshold. Budgets remain 10 steps, up to 4,000 characters of evidence context, 8,000 mock usage units, two attempts, and an initial 20 write requests per minute per fixture actor. Same-tenant mutations take the exclusive gate under the [writer matrix](02-domain-and-data-model.md#authority-writer-and-privilege-matrix). Use expected phase and revision for state changes.

| Event | Run, operation and attempt | Capacity and quota | Receipt, consumption and audit |
| --- | --- | --- | --- |
| New authorized intake | Admit `queued` / `unbound`, create input checkpoint, no attempt. Refused or malformed intake creates no run | Accepted run counts toward admission, with no slot. Queue full yields bounded admission refusal | Scoped intake/refusal evidence when identifiable. No effect, receipt or consumption |
| Pickup or resume before deadline | Claim slot and advance to `processing`. Bind one immutable proposal when available. No action ends `finished` / `no_action` | Processing holds slot. Finishing releases slot and admission quota | Versioned checkpoints and decision evidence. No receipt or consumption |
| Approval required, current permitted grant, or changed policy context | Under current policy, issue a bound request and move to `awaiting_approval` / `ready`. A valid decision permits bounded resumption. A stale policy binding needs a fresh request within the remaining deadline, otherwise finish rejected | Approval wait releases the slot and counts toward both quotas. Reacquire capacity before dispatch, and supersede an invalid pending or granted approval before issuing a replacement | Decision history is retained. Waiting or approving creates no attempt, receipt or consumption |
| Pre-dispatch refusal, decline, or expired queued/approval/workflow deadline | If no dispatch occurred, finish `rejected` with a reason. Persist a terminal run checkpoint and `terminal_at`. Close the pending approval, recording expiry or invalidation as applicable | Release any processing slot and both admission/wait quota claims in that transaction | Persist refusal or expiry audit. No effect, receipt or consumption |
| Authorized dispatch or retry | Persist `executing` / `active`, append a new `active` attempt with its generation, count and deadlines. Hand off after dispatch is durable | Matching slot is required. Current eligibility, attempt budget and applicable deadline are checked | Append dispatch evidence atomically. No receipt or consumption yet |
| Wait timeout, interruption or conflicting acknowledgment after known dispatch | Mark `reconciling` / `unresolved` and attempt `unresolved` where durable state is available. A degraded view may report uncertainty for a known dispatch while status cannot be persisted | Nonterminal. Keep slot and quota while generation can commit. Never create a parallel attempt | Record safe diagnostic where possible. Do not infer absence from timeout, missing receipt or an acknowledgment |
| Confirm stop or prevent any later effect | Under the same locks, prove receipt absence and durably close the old generation. Use attempt `fenced` for interruption or post-dispatch refusal, or `failed_no_effect` for classified failure. A documented transient failure within budget becomes operation `retryable` and run `queued` for redispatch under the overall deadline. Otherwise finish with the corresponding no-effect outcome and `terminal_at` | Release slot when absence and future-commit proof are established. A retryable run retains admission quota. A terminal run releases quota | No receipt or consumption. Persist reason, proof, outcome and fence audit. A retryable run still needs fresh dispatch and effect authorization |
| Effect succeeds from an active or unresolved generation that remains eligible | Effect commits `committed` operation and attempt with terminal fence state. Run checkpoint may remain `executing` or `reconciling` until the separate projection | Release the slot in the effect transaction. A committed operation is terminal and excluded from admission quotas even while its run summary awaits projection | Atomically commit ticket, one receipt, approval consumption if required, and required policy, approval and effect evidence. Rollback discards all of these writes |
| Reconcile receipt and project run | Authorized reads derive the committed effect from the receipt. An idempotent follow-up sets `finished` with audit complete or `audit_incomplete` with an explicit integrity incident, sets `terminal_at` and writes the final checkpoint | Both are terminal for execution and admission and hold no slot. Regular retention excludes `audit_incomplete` bundles | Verify receipt and evidence, append reconciliation once by operation and outcome, and preserve one historical effect |
| Repair audit-incomplete history | Repair from authoritative original event facts and identities. Project `finished` only after all required linkage verifies. With insufficient facts, keep terminal `audit_incomplete` and record the unresolved integrity disposition | No slot or admission quota. Maintain retention quarantine while integrity is unresolved | Append missing evidence and a repair disposition idempotently. Preserve receipt, consumption and effect |

A scheduled worker and the startup reconciler inspect supported checkpoints before taking new work. Sweep queued and approval-wait deadlines under the tenant gate on worker ticks and before counting admission quota. On database outage or lock timeout leave existing state in place and fail admission safely until authoritative cleanup can run. A retry rejected on fresh authority or waiting past the workflow deadline closes the operation without another dispatch and retains the earlier verified no-effect outcome. If a dead process held a pre-dispatch slot, verify process termination and expected state under the same locks before resetting or resuming its checkpoint.

## Transactions, recovery and API projection

**Admission.** Follow [POST /v1/runs admission](03-api-and-identity-contracts.md#run-submission-and-duplicate-authorization). After strict parsing and server-resolved authentication, take the exclusive tenant gate. Establish current own-run metadata read and ticket read from authority and ticket records without reading operations or acquiring subordinate locks. End a denied request on the generic 404 path before any operation read or admission-state check. With scope authorized, use the full `(tenant_id, requester_id, ticket_id, key_nonce)` identity and compare any existing operation's exact canonical request binding. Matching requests return authorized existing metadata or receipt, and accessible conflicts return 409. Neither path admits, enqueues or dispatches work. On absence, require current submit and applicable ticket permissions, first-use time eligibility and admission capacity. Create run, operation, immutable request binding and input checkpoint atomically. Keep the separately authorized action proposal immutable once bound.

**Concurrent first use.** The exclusive tenant gate serializes contenders. Read fresh authority and the exact identity in statements after acquiring the gate under READ COMMITTED. When the winner commits, a matching waiter sees that run and returns 200 if still authorized. A conflicting waiter returns 409 when authorized. If the first transaction aborts, a still-authorized waiter may admit the absent identity. A revocation that commits first sends a waiter through the fresh denials for its grants. `UNIQUE (tenant_id, requester_id, ticket_id, key_nonce)` backs this serialization. An unexpected uniqueness or integrity failure aborts the full admission transaction and exposes no raw database detail. Any authorized retry starts from authentication and scope authorization with the same identity. One durable operation and the existing unique receipt and fenced effect transaction enforce at most one committed simulated effect for that identity. [Database contract](02-domain-and-data-model.md) · [Controlled races](07-test-and-resource-strategy.md#operation-namespace-and-first-use-fixtures)

**Effect boundary.** Reconcile existing receipt first. When absent, the only ticket-write path checks the generation, eligible attempt state, matching durable reservation, current authority, policy, approval, ticket and result schema under the same scoped gate and locks. The [final guard](05-security-and-threat-model.md#approval-deadline-and-commitment) and effect transaction are atomic as specified in the table. Require local WAL flush with supported storage settings. The durable receipt is the definition of committed effect. An API read can project it as `successfully_committed` with audit and result availability shown separately. The final run projection can be repeated using the receipt, evidence, expected run revision and stable checkpoint/audit keys. A committed receipt cannot lose its truth because projection is delayed, blocked or interrupted.

**Unresolved.** An active generation or last-known dispatched attempt with insufficient durable evidence is nonterminal and visible as `outcome_uncertain` when the caller can be authenticated and authorized. An unavailable authorization store may require a generic 503. To close uncertainty, reconnect to the primary, take the tenant gate and locks in order, and find a verified receipt or durably establish no effect and no future commit by that attempt. If an effect wins, report its receipt and let projection catch up. If a fence wins, later commits by the previous generation fail. Keep the slot if proof is unavailable. An acknowledgment that conflicts with a receipt or durable fence is diagnostic only.

**Audit-incomplete.** A recovered receipt with missing required evidence is a committed effect and terminal for work, with no slot or quota use. Authorized viewers see `successfully_committed` with `audit_state: incomplete` and run phase `audit_incomplete`. This is an integrity incident and does not qualify as fully auditable completion. Closure requires idempotent repair from authoritative evidence or an explicit unrecoverable disposition that preserves the incomplete state and quarantine. Critical audit failure in a new effect transaction rolls everything back. Record any safe failure evidence separately once the store is reachable. Test exceptional missing linkage only in isolated fixtures or supported historical recovery projections. Repair cannot rerun the effect.

**Capacity.** Release after authoritative stop with durable closure or an independently enforced durable fence. The winning effect closes its own commit rights and releases its slot atomically. A process owner that is fenced but still occupying local worker resources must be stopped or drained before scheduling another local worker. Store or lock failure may therefore temporarily stop progress. The recovery contract covers process interruption, database transaction abort, acknowledgment loss and restart for supported local transactional effects.

## Deterministic interleavings

Use test-only barriers after admission and dispatch, before the tenant gate, after fresh authority reads, before and after the final clock sample, after durable commit before acknowledgment, and before run projection. Use separate DB sessions when racing and record which committed transitions won. Simulate a blocked audit append, stale worker after fencing, ignored conflicting ack, duplicate submissions with exact/mismatched bindings and slot exhaustion. Assert authoritative DB ticket revision, receipt count, approval consumption, slot owner and result projection. No timing sleeps establish order. [Verification plan](07-test-and-resource-strategy.md)

### Allowed action

```mermaid
sequenceDiagram
    participant API
    participant W as Worker
    participant D as PostgreSQL
    API->>D: Admit run and operation
    W->>D: Check scoped explicit allow and persist dispatch
    W->>D: Gate and validate current allow and fence
    D-->>W: Durable ticket, receipt and audit committed
    W->>D: Finalize scoped run projection
```

### Denied action

```mermaid
sequenceDiagram
    participant W as Worker
    participant P as Independent policy
    participant D as PostgreSQL
    W->>P: Evaluate bound proposal and current authority
    P-->>W: Deny
    W->>D: Persist refusal and safe reason
    Note over W,D: No dispatch or ticket change
```

### Approval-required action

```mermaid
sequenceDiagram
    participant W as Worker
    participant H as Separate human approver
    participant D as PostgreSQL
    W->>D: Persist binding and suspend run
    H->>D: Via API, decide exact binding under gate
    W->>D: Fresh check, reserve and dispatch
    W->>D: Under gate check scope, fence and expiry
    D-->>W: Atomic consumption, effect, receipt and audit
```

### Revocation before commitment

```mermaid
sequenceDiagram
    participant W as Dispatched worker
    participant A as Authority admin
    participant D as PostgreSQL
    A->>D: Gate, revoke and commit
    W->>D: Acquire gate, reread current authority
    D-->>W: Reject effect and fence attempt
    Note over W,D: No receipt or consumption
```

### Commitment before revocation

```mermaid
sequenceDiagram
    participant W as Dispatched worker
    participant A as Authority admin
    participant D as PostgreSQL
    W->>D: Lock gate, pass final guard
    A->>D: Attempt gate, wait
    D-->>W: Durable commit and release gate
    D-->>A: Acquire gate, commit revocation
    Note over W,D: Receipt remains available to authorized readers
```

### Concurrent duplicate attempts

```mermaid
sequenceDiagram
    participant A as Resume A
    participant B as Resume B
    participant D as PostgreSQL
    A->>D: Reserve current operation generation
    B->>D: Compete on same operation
    D-->>B: Existing active attempt, no second dispatch
    A->>D: Atomically commit unique effect
    B->>D: Reconcile under current read authority
    D-->>B: Existing receipt
```

### Timeout after durable commitment

```mermaid
sequenceDiagram
    participant W as Worker
    participant D as PostgreSQL
    participant R as Reconciler
    W->>D: Commit effect and release effect rights
    Note over W,D: Acknowledgment delayed or lost
    W->>R: Wait threshold elapsed
    R->>D: Read receipt and linked evidence under gate
    D-->>R: Committed
    Note over W,R: Late acknowledgment cannot reverse receipt
```

### Recovery from uncertain execution

```mermaid
sequenceDiagram
    participant R as Reconciler
    participant D as PostgreSQL
    participant W as Earlier worker
    R->>D: Reconnect and read under gate
    alt Receipt exists
        D-->>R: Confirm effect, verify audit, no retry
    else Fence succeeds and no receipt
        R->>D: Commit changed generation and outcome
        W->>D: Attempt stale generation
        D-->>W: Denied by active fence check
    else Authority unavailable
        D-->>R: Outcome uncertain, preserve reservation
    end
```
