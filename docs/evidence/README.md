# Codex evidence pack

| Record | Contents |
| --- | --- |
| [Understand stage record](stage-01-understand.md) | Task objective, configuration provenance, decisions, actions and review status. |
| [Environment summary](environment-summary.md) | Point-in-time repository, tool and hardware observations. |
| [Verification report](verification-report.md) | Documentation checks, commands, results and their limitations. |
| [Understand remediation](stage-01-remediation.md) | AG-UNDERSTAND-003 changes and verification for findings reported by AG-UNDERSTAND-002. |
| [Publication preparation](stage-01-publication-preparation.md) | AG-UNDERSTAND-005 maintainer decisions, reported AG-UNDERSTAND-004 outcome and the discovery candidate's inventory, checksums and verification. |
| [Design entry](stage-02-design-entry.md) | AG-DESIGN-001 maintainer approval, published baseline, current instruction checksum, planned Design sequence and verification. |
| [Consolidated Design](stage-02-design.md) | AG-DESIGN-002 deliverables, baseline verification, measured inventory, documentation checks and review conditions. |
| [Design remediation](stage-02-design-remediation.md) | AG-DESIGN-004 dispositions for the five AG-DESIGN-003 findings and the AG-DESIGN-006 follow-up on duplicate admission. |
| [Build entry](stage-03-build-entry.md) | AG-BUILD-001 approval, Design closure provenance, remaining gates and stage-entry verification. |
| [Python foundation](stage-03-build-foundation.md) | AG-BUILD-002 domain contracts, unit-test results, requirement mapping and remaining checks. |
| [Typed provider](stage-03-build-provider.md) | AG-BUILD-003 provider contracts, deterministic mock behavior, unit-test results and remaining checks. |
| [Independent policy evaluator](stage-03-build-policy.md) | AG-BUILD-004 policy and authority contracts, fail-closed decisions, unit-test results and remaining checks. |
| [Support workflow orchestration](stage-03-build-workflow.md) | AG-BUILD-005 v1 contracts, pre-dispatch decisions, component-level tests and acceptance coverage limits. |
| [Retrieval foundation](stage-03-build-retrieval.md) | AG-BUILD-006A pure evidence selection, synthetic workflow checks and the deferred PostgreSQL feasibility gate. |

Each stage record describes its task at the time it ran. The Build entry record documents the current approval and explains which Design review records are available.

Use **PASS** when a checked condition holds, **FAIL** for an executed check that disproves it, **NOT RUN** when no check ran, **BLOCKED** when a prerequisite prevents execution and **NOT IMPLEMENTED** for absent planned application functionality. Write sanitized stage evidence here. Keep raw or private artifacts outside public evidence and review the release candidate for private information before publication.
