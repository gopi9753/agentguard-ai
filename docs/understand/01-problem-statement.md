# Problem statement

When an AI agent can retrieve enterprise knowledge and request tool actions, the organization needs a way to verify who requested an action, what data informed it, what policy authorized it, and whether it occurred. A wrong answer can mislead an operator. A wrong action can expose another tenant's records or change business state. Recovery matters when a run pauses for approval or stops between an action and recording its outcome.

| Evidence status | Working statement |
| --- | --- |
| Verified project fact | The repository is at discovery and has project engineering instructions. Platform capabilities and market evidence have yet to be established. [Verification evidence](../evidence/verification-report.md) |
| Problem framing | Shift authorization and durable action recording into software that can be exercised by deterministic tests. Treat prompts, documents and tool outputs as untrusted content. [OWASP guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) |
| Proposed engineering decision | Demonstrate the control boundary on a synthetic support task with one constrained simulated action. [Scope](09-scope-and-non-goals.md) |
| Unvalidated market hypothesis | Small platform teams may value portable evidence and approval controls enough to try an independently runnable workflow. [Validation plan](15-market-validation-plan.md) |

Discovery will test whether the problem occurs often enough, creates measurable manual work, and has an identifiable evaluator and approval owner. No competitor comparison, customer interview, market sizing or demand validation was performed.
