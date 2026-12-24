# AG-BUILD-006A — Database-independent RAG foundation

## Objective and baseline

The maintainer authorized an interim Stage 03 Build task for pure retrieval components and synthetic workflow checks. The maintainer reported approximately 1 GiB of available RAM against the approved 2 GiB AC-035 starting threshold. AC-035 is deferred and remains required with status **NOT RUN**. Database-dependent Build is **BLOCKED** pending a separately authorized rehearsal with a measured **PASS**. Reconfirm the gate at release. The 55-day roadmap is unchanged. Additional financial expenditure was INR 0. [Feasibility gate](../design/07-test-and-resource-strategy.md#ac-035-authorization-and-measured-rehearsal)

The local Windows workspace was clean on `main` at `024b8582d0997bb0d04a4d83502ce5c0b9cdd6cf`, two commits ahead of the local `origin/main` tracking ref. Python was 3.12.10. The session identified its model as GPT-6.2 Sol. Reasoning effort is **NOT VERIFIED**. The workspace used managed filesystem permissions and required no escalation.

## Implementation and decisions

- `EligibleKeywordMatches` is a frozen, slotted value bound to an existing `EvidenceQuery`. The caller represents the upstream keyword order as nonempty tuples of equally ranked `ScopedSourceUnit` values, ordered from highest rank to lowest. This implementation interface preserves upstream ordering and equality without choosing a scoring formula or score type.
- `select_keyword_evidence` uses the stable chunk identity from the domain schema to break ties by document UUID, version and ordinal. `SourceReference.chunk_key` also supplies that identity to the existing provider duplicate check. Selection retains the original scoped units, source IDs, text and references. `heapq.nsmallest` takes only the needed units from each visited rank group. The five-unit cutoff and existing 800-character per-unit validation bound provider context to 4,000 characters. The input contract validates all supplied matches, including those past the cutoff, and assumes the upstream candidate relation is bounded by the caller.
- Selection returns the existing immutable `EvidenceBatch`. An empty result reaches the existing deterministic provider and workflow as `insufficient_evidence` without a proposal. A nonempty match can still be insufficient under the fixture rubric. For cited answers and gaps alike, the workflow preserves the references to every supplied context unit as dependencies. When an acknowledgment proposal is present, the existing policy evaluator independently resolves what can proceed.
- The approved P0 design assigns keyword query processing, match predicates and rank calculation to a fixed PostgreSQL text-search configuration. The concrete configuration, query constructor, tokenization, matching predicates and scoring function still need specification for the gated adapter. The synthetic tests supply already matched and ranked units to verify rank preservation and tie-breaking. [Retrieval design](../design/04-agent-rag-mcp-design.md#authorized-knowledge) · [Chunk identity](../design/02-domain-and-data-model.md#table-contracts)

## Security boundary and requirement mapping

The selector rejects a mismatched query, malformed groups, duplicate chunk keys and foreign-tenant units. These are structural checks. The caller must first establish current tenant, requester, source, document and version eligibility. A stale grant or incorrectly labeled same-tenant match requires an authoritative check upstream. The selector has no repository or effect port. It performs no I/O. Synthetic workflow tests exercised the real provider and policy path up to the pre-dispatch boundary. Effective authorization, revocation, historical withholding and guarded mutations require the later PostgreSQL implementation. [Security design](../design/05-security-and-threat-model.md) · [Historical authorization](../design/04-agent-rag-mcp-design.md#historical-authorization)

| Requirement and planned check | Partial unit evidence | Pending verification |
| --- | --- | --- |
| FR-003 · AC-003/T-003 | Repeated selection, stable rank ties, context cutoff and workflow/provider compatibility | Assembled runtime, persistence and dispatch checks |
| FR-004 · AC-004/T-004 | Supplied relevant matches, empty and irrelevant-query fixtures, exact references, complete context dependencies and abstention for unsupported evidence | Keyword processing and scoring, authorized corpus retrieval, provenance persistence, revocation and historical projection |
| FR-006, NFR-002 · AC-006/T-006, AC-026/T-026 | A matching acknowledgment fixture still produces `Rejected` when independent authority is unavailable | Current authority ordering and guarded effect enforcement |
| NFR-001 · AC-025/T-025 | Query, requester and tenant mismatch rejection and failure before provider invocation | Effective tenant isolation and current document grants |
| NFR-004 · AC-028/T-028 | Five-unit and 4,000-character boundaries, oversized unit rejection | Durable capacity, queue limits and fencing |

All 35 planned acceptance tests and research experiments are **NOT RUN**. The component tests demonstrate immutable contracts, bounded selection, deterministic ordering and provenance. They provide reusable test cases for later groundedness work. Retrieval quality and performance remain unmeasured.

## Verification

| Check | Outcome |
| --- | --- |
| Baseline suite | **PASS**. 79 passed, 0 failures, errors or skips. Unittest 0.048 s, PowerShell wall time 957 ms, exit 0. |
| Focused retrieval suite | **PASS**. 17 passed, 0 failures, errors or skips. Unittest 0.009 s, PowerShell wall time 1,118 ms, exit 0. |
| Full suite | **PASS**. 96 passed, 0 failures, errors or skips. Unittest 0.049 s, PowerShell wall time 970 ms, exit 0. |
| Syntax and imports | **PASS**. Compiled and imported 12 source and 7 test files in memory, exit 0. |
| File integrity | **PASS**. Both protected SHA-256 digests matched the baseline and the files matched `HEAD` byte for byte. The 13 historical evidence files and all six existing test files matched `HEAD` byte for byte, exit 0. |
| Traceability | **PASS**. Four authoritative registers matched `HEAD` byte for byte, with reciprocal links across 35 requirements, 35 criteria and 35 planned tests. Priorities remain 19 P0, 13 P1 and 3 P2. Exit 0. |
| Git diff and whitespace | **PASS**. Reviewed five tracked edits and three new files. Tracked and index whitespace checks exited 0. No-index whitespace checks exited 1 for differences from `/dev/null`, with zero whitespace diagnostics. The index was empty. |
| Documentation links | **PASS**. Relative Markdown targets and section anchors resolved across the five affected documents, exit 0. |

```text
AGENTS.md                        E6554D4DFC2871BE1CEF2D4E7AD53CA761F8D9D3CF1A50C348056796766CC99C
docs/planning/roadmap-55-days.md  17B87B5C7706F4EF344D5AF9951CD0D062AFF89DB2B9C5126102E14E2F6E8470
```

Commands ran from the repository root. PowerShell timed each test process with a `Diagnostics.Stopwatch` and propagated its exit status. The full discovery command was run before and after the changes.

```powershell
git status --short --branch
git log -5 --oneline
git rev-parse --show-toplevel HEAD
git --no-pager log -1 --format='%H'
python --version
Get-FileHash -Algorithm SHA256 -LiteralPath AGENTS.md,docs/planning/roadmap-55-days.md | Format-List
git diff --exit-code HEAD -- AGENTS.md docs/planning/roadmap-55-days.md docs/evidence docs/design/09-requirements-traceability.md
$env:PYTHONPATH='src'
python -B -m unittest discover -s tests/unit
python -B -m unittest discover -s tests/unit -p 'test_retrieval.py' -v
git diff --check
git diff --cached --exit-code
git diff --cached --check
git diff --stat
git diff -- README.md CHANGELOG.md docs/evidence/README.md docs/planning/implementation-backlog.md src/agentguard/domain/provider.py
git diff --no-index --check -- /dev/null src/agentguard/retrieval.py
git diff --no-index --check -- /dev/null tests/unit/test_retrieval.py
git diff --no-index --check -- /dev/null docs/evidence/stage-03-build-retrieval.md
git status --short --branch --untracked-files=all
```

Repository reads used `Get-Content`, `rg` and `rg --files`. The `python -I -B -` verifiers used `compile` and `importlib` for source and tests, `hashlib.sha256` for both protected files, `git ls-tree -r --name-only HEAD` and `git show HEAD:<path>` for historical content, register parsing for IDs and priorities, and relative link and Markdown heading checks. The baseline `git diff --exit-code HEAD` command above ran before evidence changes.

## Files and status

| File | Change |
| --- | --- |
| `src/agentguard/retrieval.py` | Added the pure query-bound match contract and bounded selector. |
| `src/agentguard/domain/provider.py` | Reused the existing chunk identity through `SourceReference.chunk_key`. |
| `tests/unit/test_retrieval.py` | Added 17 deterministic standard-library unit tests with synthetic integration doubles. |
| `docs/evidence/stage-03-build-retrieval.md` | Added this evidence record. |
| `README.md`, `CHANGELOG.md`, `docs/evidence/README.md`, `docs/planning/implementation-backlog.md` | Recorded the retrieval foundation, evidence and feasibility gate. |

Maintainer review is pending. `main` remains at the baseline commit with five modified tracked files and three untracked files. The task has no related Git commit. The next planned task is the separately authorized native PostgreSQL AC-035 feasibility rehearsal once available RAM meets the starting threshold. Stage 03 Build remains active.
