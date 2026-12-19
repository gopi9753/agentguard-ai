# User personas

These proposed roles describe workflow needs to validate in interviews. A single person may hold several roles in a small team, subject to approval constraints.

| Persona | Job and pain point | Observable success in a pilot |
| --- | --- | --- |
| Platform operator | Configure a bounded workflow, run it reliably and diagnose failures without reading sensitive payloads. | Completes setup from supplied instructions and identifies the reason for a stopped run from scoped evidence. |
| Support requester | Use authorized support knowledge and request an action with minimum manual context gathering. | Submits a synthetic case and can verify the cited knowledge or see that evidence was insufficient. |
| Human approver | Review a particular action with enough context to understand its effects. | Can recognize the exact action, decline or grant it and verify that an approval cannot be applied to a changed action. |
| Security or audit reviewer | Trace who requested, allowed or executed an action and check tenant isolation. | Reconstructs a denied and an approved run from sanitized evidence, with read-only privileges. |
| Evaluation researcher | Compare repeatable system variants and distinguish modeled provider behavior from measured model behavior. | Repeats fixture evaluation with recorded settings and reproduces reported metrics. |

The [use cases](05-use-cases.md) describe the fixture tasks each role can observe.
