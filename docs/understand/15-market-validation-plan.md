# Customer discovery and business validation

The first hypothesis is that platform and security teams have recurring approval and evidence work around AI agents and that they can use a self-hosted pilot without privileged customer data. A second hypothesis is that the proposed workflow reduces active review effort while preserving evidence correctness. Both remain unvalidated. Customer interviews and competitor research are planned discovery activities.

## Interviews

Recruit six to eight opt-in practitioners across at least three teams, including operators, approvers and reviewers. Start with existing professional contacts only if the maintainer authorizes outreach. Use a short consent statement and store only redacted observations and role descriptors. Ask for process examples without private artifacts.

1. Tell me about the last time a proposed automation needed approval. What triggered it and who made the call?
2. How did you establish which permissions applied and whether a change actually occurred?
3. How often do investigation, evidence collection or restarts require manual effort?
4. Which tool operations and knowledge sources would you keep out of a pilot?
5. Who owns setup, security review and the decision to use a new workflow?
6. What evidence, setup effort or operating requirements would make you stop?
7. Can you name a low-risk synthetic scenario and schedule one review session?
8. Which approval, governance and audit tools or systems do you use today? Which evidence do you assemble manually, from what source and by whom? For example, ask about approver identity, effective permissions, decision timestamps, a change receipt and reconciliation after failure.

Summarize frequencies and themes with denominators. Record counterexamples, recruitment bias and unanswered questions. Do not treat reported interest as a pilot commitment.

## Pilot and decision rule

After the demo is available and consent is recorded, run at most two initial synthetic team pilots. Use the documented current workflow for each team's comparator. Capture its tool categories, approval handoffs and manual evidence steps. When the real workflow requires access to live systems, reproduce those steps on approved synthetic artifacts and label it as a reconstruction. Use matched case pairs of equivalent complexity, expected actions and evidence tasks with each workflow. Counterbalance order where practicable and disclose material differences in starting configuration or operator familiarity.

Use the same who/what/why/outcome rubric and record evidence accuracy, omissions, approval outcomes, and any operator assistance. Record elapsed setup time and active operator setup minutes separately from per-case active reviewer minutes, and separate waiting from active work. Report paired reviewer time deltas and evidence quality by team, with the setup context and any manual steps that the pilot replaces or still requires.

| Signal | Proposed decision |
| --- | --- |
| At least three distinct teams describe a recent concrete approval or audit problem, and two name an owner and agree to a pilot. | Continue with a small pilot and record why the sample may be biased. |
| Fewer than three distinct teams describe a concrete problem or fewer than two consent to pilot. | Revise the segment or workflow and interview again before expanding scope. |
| At least two teams finish the pilot, median paired active review time improves at least 20%, rubric accuracy is maintained or improves, and affected security checks pass. | Consider a limited follow-on validation round. |
| Evidence quality drops, an unauthorized synthetic effect occurs, or setup is unacceptable to both teams. | Stop the pilot, investigate and revise before another round. |

Track setup time, active review minutes, evidence completeness and operator repeat-use intent. Explore willingness to maintain or sponsor the workflow only after concrete usage, without implying demand or revenue. Publish a sanitized portfolio demonstration and discuss engineering evaluation and reproducibility as career evidence when approved. [Success metrics](10-success-metrics.md)
