# Codex evidence pack

| Record | Contents |
| --- | --- |
| [Understand stage record](stage-01-understand.md) | Task objective, configuration provenance, decisions, actions and review status. |
| [Environment summary](environment-summary.md) | Point-in-time repository, tool and hardware observations. |
| [Verification report](verification-report.md) | Documentation checks, commands, results and their limitations. |
| [Understand remediation](stage-01-remediation.md) | AG-UNDERSTAND-003 changes and verification for findings reported by AG-UNDERSTAND-002. |
| [Publication preparation](stage-01-publication-preparation.md) | AG-UNDERSTAND-005 maintainer decisions, reported AG-UNDERSTAND-004 outcome, current inventory, checksums and candidate verification. |

Each stage record describes its task at the time it ran. Use the publication preparation record for the current inventory and sanitized instruction checksum.

Use **PASS** when a checked condition holds, **FAIL** for an executed check that disproves it, **NOT RUN** when no check ran, **BLOCKED** when a prerequisite prevents execution and **NOT IMPLEMENTED** for absent planned application functionality. Write sanitized stage evidence here. Keep raw or private artifacts outside public evidence and review the release candidate for private information before publication.
