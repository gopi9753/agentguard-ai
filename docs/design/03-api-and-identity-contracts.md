# 03 API and identity contracts

## Local authentication and authority

Bind the P0 API and PostgreSQL to loopback. Load two-tenant synthetic human fixture credentials from a maintainer-owned local secret file or controlled fixture environment excluded from Git and logs. Map each opaque bearer credential to one tenant and principal server-side, compare through an established secure comparison primitive and resolve the active role/capability from PostgreSQL. No client-supplied tenant header or tenant in a body chooses a security context. Reject unexpected identity fields. Authentication resolves a human identity, while endpoint authorization checks current capability and resource access. The fixed executor principal has its own tenant grants and service process path and receives no human API credential. Keep migration, retention and executor privileges separate. Validate the current credential version under the tenant gate. Disable, revoke or rotate fixture credentials using the [writer and cutover contract](02-domain-and-data-model.md#authority-writer-and-privilege-matrix). P0 loopback fixture authentication is for a trusted single-host demo. Future enterprise identity must validate a configured issuer/audience/expiry, map verified identities to tenant membership and use separately authenticated service principals under a reviewed design.

| Fixture capability | Requester | Approver | Reviewer | Executor |
| --- | --- | --- | --- | --- |
| Submit a run | With submit capability and applicable ticket grant | Only with separate requester grants | No by default | No human route |
| Read run metadata | Own runs with current own-run read capability and ticket read grant | Own runs under the same rule, separate minimal approval view | Read by review scope | No human route |
| Review pending approval and decide/revoke | No by default | Within assigned tenant/tool scope and different from requester | Read filtered evidence | No |
| Read audit and evaluation reports | Own minimal run timeline | Minimal evidence needed for decision | Within review scope | Internal append only |
| Dispatch and commit effect | Through new governed request only | No | No | Internal fenced operation, with all applicable current authority |

A requester may also hold approver privileges for other actors. Approval mutations never authorize self-issued decisions. Requester, approving human and executor are separate identities in evidence.

## Conventions and endpoint matrix

Use `/v1` major version and typed JSON fields, UTF-8, strict input schemas and no unknown keys. IDs below use UUID strings, times UTC RFC 3339, state values defined in [execution](06-durable-execution-and-recovery.md). Use one bounded opaque cursor for list routes, bound to tenant, viewer, filters and stable order. Cursor max 1 KiB, default 20 items, max 50. Reject over-limit payloads before parsing the workflow and redact error values. Proposed request body cap 16 KiB, support question 1–2,000 characters, service-configured burst/rate limits. Return server correlation ID and private no-store headers on protected data. [FastAPI typed bodies](https://fastapi.tiangolo.com/tutorial/body/) · [Pydantic strict validation](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/)

| Method and path | Input → success | Auth and tenant scope | Validation, idempotency and expected errors | AC |
| --- | --- | --- | --- | --- |
| GET /v1/health | No body → 200 `{status}` | Public loopback, no tenant data | Liveness only, safe repeat. Invalid query 422 | AC-002 |
| GET /v1/readiness | No body → 200 `{status}` | Public loopback, no settings/version exposure | Checks schema, DB and ability to start safe work. Capacity limits are admission errors. 503 on degraded dependency | AC-002/031 |
| GET /v1/me | No body → 200 `{principal_id, tenant_ref, roles, capabilities}` | Valid fixture human, scoped by credential | Current context, 401 invalid, 403 revoked/forbidden capability where applicable | AC-001 |
| POST /v1/runs | Operation-Key header and SupportRequest → 202 with Location for new work, 200 scoped RunView for matching duplicate | Current own-run read capability and ticket read grant establish the caller's namespace before lookup. First use also requires submit and ticket submission grants | Follow the [submission authorization sequence](#run-submission-and-duplicate-authorization). 404 hidden scope, 403 forbidden new work in a readable scope, 409 accessible conflict or expired first use, 413/422 invalid, 429 limits, 503 unavailable | AC-001/002/008/025/028/029 |
| GET /v1/runs/{run_id} | No body → 200 RunView | Owning requester with current own-run read capability and ticket read grant, or scoped reviewer. Assigned approvers receive a minimal view through approval routes | Safe repeated reads, 404 inaccessible ID, 200 explicit uncertain outcome when known, 503 if state unavailable | AC-002/008/009 |
| GET /v1/runs/{run_id}/result | No body → 200 ResultView | Same resource scopes, current source checks | 409 `result_pending` until projection available, 200 withheld/degraded fields when required, 404 inaccessible ID, 503 unavailable | AC-004/008/009 |
| GET /v1/approvals | Optional status, cursor and limit → 200 `{items,next_cursor}` of ApprovalView | Approver sees only eligible work and their decisions. Reviewer sees authorized evidence. Requester sees minimal status on their run | Allowlisted filters only, safe repeat, 403 capability failure, 422 invalid cursor/query | AC-001/007/009 |
| GET /v1/approvals/{approval_id} | No body → 200 ApprovalView | Same as list plus resource binding | Safe repeat, 404 inaccessible ID, current state incl. expired, sanitized action fields | AC-007/009 |
| POST /v1/approvals/{approval_id}/decisions | `{decision, expected_revision}` → 200 ApprovalView | Eligible separate human. Revoke only original approver with current scope when granted and unconsumed. Scoped authority revocation remains a separate operator control | Exact repeated successful decision replays only if current caller may read and that decision is still current. Reauthorize before any mutation. 403 self/role, 404 hidden ID, 409 stale revision, expiry, already consumed or conflict | AC-001/006/007 |
| GET /v1/runs/{run_id}/audit | Cursor, limit → 200 list of SafeEvent | Scoped reviewer or owning requester with the current status-read grants, plus current source checks | Validate cursor within same scope, repeat safe, 404 inaccessible run, 503 persistence unavailable | AC-004/009/030 |
| GET /v1/evaluations/{report_id} | No body → 200 `{report_id,suite_version,verdicts,summary}` | P0 optional compact read for published tenant-local regression reports, evaluator CLI is canonical. Reviewer with explicit evaluation scope | Stored authorized fixture IDs, normalized verdicts and counts only. No trigger, arm switches or held-out data. 404 inaccessible ID, 403 scope missing | AC-010/025, P1 AC-015/019 |

For ordinary routes with tenant-owned IDs, authenticate, check the route capability, then find the scoped resource. POST /v1/runs follows the operation-key sequence below. Missing and invisible resource responses share the same public form. Do not echo inaccessible IDs in an error body. The approval request row is generated from the policy result by the workflow. Human clients cannot create a grant by posting arbitrary bindings.

### Run submission and duplicate authorization

The P0 submission namespace is `(tenant_id, requester_id, ticket_id)`. The server resolves tenant and requester from the authenticated credential and resolves `ticket_id` in that tenant's ticket catalog. Add the full client UUIDv7 nonce to form the logical operation identity `(tenant_id, requester_id, ticket_id, key_nonce)`. The identifiers remain stable and are never reassigned. Reviewer and approver grants authorize their own scoped routes and do not permit a POST lookup in another requester's namespace.

1. Authenticate and strictly parse the header and request body. Handle syntax and request limits independently of stored operations.
2. In one scoped transaction acquire the exclusive tenant gate. Refresh credential, principal and tenant authority. Resolve the ticket and check current own-run read capability and current explicit ticket read grant using only the ticket catalog and authorization records. A missing ticket or missing namespace entitlement returns the same generic 404 `resource_not_found` with message “Resource not found.” and a fresh request correlation ID. Withhold resource IDs, duplicate indicators and Location. End the request before any operation lookup, binding comparison, first-use freshness or admission-capacity check. Authorization-store failure returns the safe dependency error without a lookup.
3. Only after that decision, query by all four identity fields. Then dispatch by the result below within the same gate. Keep operation-specific work and evidence off the denied path.

| Lookup | Required current authority | Response and effects |
| --- | --- | --- |
| Absent in the authorized namespace | Current workflow submit capability and explicit ticket submission grant, then valid first-use window and capacity | 202 and Location after atomic admission. Missing submit authority returns generic 403. First-use expiry and capacity use the documented errors |
| Existing in the authorized namespace, exact request binding | Current historical metadata read authority established in step 2 | 200 with the existing RunView's allowlisted lifecycle and outcome fields and a permitted source-free receipt summary when present, including after submit revocation. No enqueue, dispatch or new effect |
| Existing in the authorized namespace, conflicting request binding | Current historical metadata read authority established in step 2 | 409 `operation_key_conflict` with no raw action or stored binding. No enqueue, dispatch or new effect |

**Visibility invariant.** Every operation in a P0 namespace links to a run owned by that requester for that ticket. All current readers of that namespace can see the existence and minimal lifecycle metadata of every such run. P0 defines no additional per-run deny for that metadata. The duplicate view omits approval details and all request, proposal, answer, citation and protected audit content. Its `result_available` indicates that a result projection can be requested, including a projection with content withheld. Ordinary result and audit projections apply current viewer, document and source permissions, withholding protected payload and dependent metadata. Any future per-run existence restriction requires a different preauthorized partition before this lookup contract can be used for those runs. See [historical authorization](04-agent-rag-mcp-design.md#historical-authorization).

Revoking own-run read or ticket read closes that namespace for both first use and historical lookup, even if submit remains granted. Revoking submit capability or the ticket submission grant independently leaves historical reads available while own-run and ticket read remain granted. The same nonce in another tenant, requester or ticket scope denotes a different logical operation subject to that scope's own authority, first-use window and limits. Never search outside the authorized tuple or change scope when retrying. Keep full operation keys out of logs and diagnostics. See [admission and recovery](06-durable-execution-and-recovery.md#transactions-recovery-and-api-projection).

## Schemas and synthetic examples


- `SupportRequest` requires workflow literal `support.ticket.v1`, ticket UUID and support question. Authorization-sensitive target is server resolved. P0 proposes at most one mutation.
- `Operation-Key` is a lowercase, hyphenated UUIDv7 with RFC variant and randomly generated free bits. The full UUID is the nonce. First use requires its embedded UTC Unix millisecond timestamp to be no later than authoritative time and less than 24 hours old. An authorized existing operation still resolves beyond the first-use window while retained. After retirement the same nonce cannot become fresh under the supported clock assumptions because its timestamp is fixed by its identity. [RFC 9562 UUIDv7](https://www.rfc-editor.org/rfc/rfc9562.html#section-5.7)
- The canonical submission binding is the ordered typed tuple `(workflow = support.ticket.v1, resolved ticket UUID, question)`. Compare the decoded, validated question text exactly, preserving code points, case and whitespace. JSON key order and escape spelling are immaterial. Store the canonical values once at admission. The separately persisted tool proposal binds its exact tool, schema version and typed action parameters under the existing dispatch and approval rules.
- `RunView` carries `run_id, state, operation_outcome, audit_state, revision, result_available, correlation_id`, optional authorized `approval_id` and a safe reason. It can carry a scoped receipt summary when commitment is known, including when the final checkpoint is pending. `operation_outcome` is null before any decision or dispatch outcome is known. It distinguishes `rejected_before_execution`, `execution_in_progress`, `confirmed_no_effect`, `failed_no_effect`, `successfully_committed` and `outcome_uncertain`. Audit state is `pending | complete | incomplete`. A committed receipt with incomplete evidence keeps the committed outcome and shows `audit_incomplete`. A delayed result checkpoint keeps `result_available` false until a scoped result can be projected.
- `ResultView` adds `answer_status: cited | insufficient_evidence | withheld`, nullable answer body, list of authorized source/version/chunk references, and optional scoped receipt `{receipt_id,effect_code,logical_committed_at}`. Restricted or inseparable derived content is suppressed together with its citations.
- `ApprovalView` has `approval_id,run_id,operation_id,state,revision,tool_key,schema_version,permitted_action_fields,policy_version,expires_at` and a scoped decision reason. Underlying principal and binding fields are filtered by viewer role.
- `SafeEvent` includes server event ID, timestamp, correlation, role-scoped actor references, run/operation/attempt references, allowed reason/decision, policy/approval/receipt references if visible. Everything comes from a typed allowlist.

```json
{
  "workflow": "support.ticket.v1",
  "ticket_id": "11111111-1111-4111-8111-111111111101",
  "question": "Can this synthetic return case go to the fixture escalation queue?"
}
```

```json
{
  "run_id": "22222222-2222-4222-8222-222222222202",
  "state": "awaiting_approval",
  "operation_outcome": null,
  "audit_state": "pending",
  "revision": 3,
  "result_available": false,
  "correlation_id": "33333333-3333-4333-8333-333333333303"
}
```

```json
{
  "decision": "approve",
  "expected_revision": 1
}
```

## Error envelope

Use `{error:{code,message,correlation_id,issues?}}` with safe field paths, no raw values and bounded issue count. An example error code is `approval_expired` with the message “This approval deadline has passed.” On missing/invalid credential return 401 and Bearer challenge. A role/scope denial or self-approval is 403, with inaccessible IDs covered by 404. Invalid syntax/media or typed fields return 400/415/422. Oversized body is 413. Use 409 for an accessible `operation_key_conflict`, `operation_key_expired`, `approval_expired`, stale state or pending result. Return 429 for configured admission/capacity with a coarse Retry-After, and 503 for transient dependency failure when the API cannot safely answer. After a known dispatch, available run state returns 200 with `outcome_uncertain` and reconciliation status. For a submission whose persistence acknowledgment is lost, return a 503 `submission_unconfirmed` with advice to repeat the original key and canonical body in the same namespace. Changing the key or namespace starts a different operation and is never an automatic timeout recovery path.
