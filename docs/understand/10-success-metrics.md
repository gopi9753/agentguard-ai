# Success metrics

## P0 release gates

All P0 acceptance checks must pass on the declared synthetic fixtures. The denominator is the frozen acceptance suite and the run records must identify each case. Required observations include zero effects whose logical commitment point follows effective authorization invalidation under the approved database guard contract, zero unauthorized or duplicate simulated effects, zero cross-tenant or same-tenant revoked-source disclosures, and complete durable audit linkage for every committed effect. Uncertain outcomes and missing evidence are reported explicitly. The reproducible local demo and PostgreSQL release evidence must fit the measured resource and additional software budgets. Zero observed events are scoped to the evaluated cases. [Acceptance criteria](11-acceptance-criteria.md)

## Learning and performance measures

| Measure | Calculation or observation | Interpretation |
| --- | --- | --- |
| Scenario completion | Requests that satisfy the case rubric divided by eligible requests, including safe abstentions only when expected. | Report failures by cause and fixture cohort. |
| Human approval overhead | Time from approval request to decision, approval attempts per relevant run and active review minutes per case. | Report queue wait separately from machine latency. Synthetic scripted waits carry no business claims. |
| Setup and investigation effort | Record one-time setup elapsed time and active operator minutes separately. Compare paired active reviewer minutes for who, what, why and outcome, with rubric accuracy. | Use each participant's documented current workflow or a representative synthetic reconstruction as the comparator. |
| Resource and performance | End-to-end p50/p95, p95 paired policy overhead, throughput, token counts where available, peak RAM and GPU memory, and minimum system headroom. | Record conditions and exclusions. Measure simulated approval wait separately from machine execution. Later performance goals are aspirational. |
| Feedback milestone | Count of teams that complete a consented pilot and name an operator, evaluator and viable next use case. | A pilot signal informs scope and does not establish adoption or revenue. |

Use the [market validation plan](15-market-validation-plan.md) for discovery thresholds and the [research protocol](../../research/research-protocol.md) for experimental metrics.
