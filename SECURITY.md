# Security

AgentGuard AI is in Build. Application functionality is **NOT IMPLEMENTED**, and runtime security checks are **NOT RUN**. A coordinated disclosure process, supported release versions and response commitments require maintainer review before a software release.

Raise documentation concerns with the maintainer using a channel you already share. Keep sensitive findings and credentials out of public reports. Use a mutually agreed private channel for sensitive details when one is available.

Future release review includes server-side authorization and tenant isolation, action-specific approvals, restricted tool execution, and redacted audit evidence. Model and document content cannot grant authority. The [risk register](docs/understand/13-risk-register.md) records threat scenarios and [acceptance criteria](docs/understand/11-acceptance-criteria.md) define the evidence required before claiming a control works. [OWASP prompt injection guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

Review the proposed controls and residual risks in the [security architecture and threat model](docs/design/05-security-and-threat-model.md).
