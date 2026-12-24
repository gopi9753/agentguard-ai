# Changelog

## Unreleased

- Established the Understand-stage product, scope, requirements, roadmap, research protocol and verification evidence for AG-UNDERSTAND-001.
- Added repository guidance for contributions, security disclosures, ignored local artifacts and line endings.
- Revised Understand-stage authorization, recovery, audit and historical access requirements, the PostgreSQL feasibility gate, research and market validation plans, and Git hygiene. [Remediation record](docs/evidence/stage-01-remediation.md)
- Recorded the maintainer's MVP scope approval and the focused rereview outcome. Prepared the local discovery publication candidate with portable engineering instructions and the approved Apache License 2.0. [Publication preparation record](docs/evidence/stage-01-publication-preparation.md)
- Recorded the published discovery baseline at `2497d83` and the maintainer's approval to close Understand and enter Design. Updated the engineering instructions and lifecycle records for design work. [Design entry record](docs/evidence/stage-02-design-entry.md)
- Prepared the consolidated architecture, control and verification plans for independent Design review. [Consolidated Design evidence](docs/evidence/stage-02-design.md)
- Closed Design and entered Stage 03 — Build with maintainer approval. Sequenced database-independent P0 implementation first. Database-dependent work remains blocked pending a separately authorized AC-035 rehearsal with a measured PASS. [Build entry record](docs/evidence/stage-03-build-entry.md)

- Implemented the database-independent Python foundation in AG-BUILD-002, including typed domain models, action bindings, identity contracts and lifecycle validation. All 23 unit tests passed at this milestone. [Foundation evidence](docs/evidence/stage-03-build-foundation.md)
- Added the typed provider interface and offline deterministic mock in AG-BUILD-003, with structured output and citation validation. All 39 unit tests passed at this milestone. [Provider evidence](docs/evidence/stage-03-build-provider.md)
- Added the independent policy evaluator in AG-BUILD-004. It checks scoped permission facts for bound acknowledgments, applies explicit versioned rules, and returns a structured allow, deny or require-approval decision. The approval-required unit cases use a synthetic rule. [Policy evaluator evidence](docs/evidence/stage-03-build-policy.md)
- Assembled the database-independent `support.ticket.v1` workflow in AG-BUILD-005, with scoped retrieval and independent authority ports, bounded provider calls, and typed pre-dispatch outcomes. [Workflow evidence](docs/evidence/stage-03-build-workflow.md)
- Added query-bound evidence selection in AG-BUILD-006A. It accepts caller-supplied eligible keyword matches, applies stable ties and context limits, and preserves provenance through the existing provider and workflow contracts. PostgreSQL search and current-grant checks remain gated. [Retrieval evidence](docs/evidence/stage-03-build-retrieval.md)

The end-to-end support application and real LLM integration remain unimplemented. Production security remains unverified. All 35 planned acceptance tests remain **NOT RUN**. Database-dependent implementation remains **BLOCKED** pending a separately authorized AC-035 rehearsal with a measured PASS. No release has been made.
