# Understand-stage publication preparation

| Field | Record |
| --- | --- |
| Task | AG-UNDERSTAND-005 |
| Stage and date | 01 — Understand, 2026-12-18 |
| Objective | Prepare and verify the local discovery documentation candidate for future authorized public GitHub publication. |
| Prompt summary | Verify the discovery baseline, sanitize the candidate, adopt the approved license, record maintainer decisions and check inventory, traceability and Git state. |
| Configuration | The maintainer reported GPT-6.2 Sol, Medium reasoning effort, Local Windows and Ask for approval. Local Windows was observed. The selected model, reasoning effort and named approval setting are **NOT VERIFIED**. |
| Related Git commit | None. The repository is on unborn `main`. |

## Maintainer decisions and prior review

The maintainer approved the MVP scope and the 19 P0, 13 P1 and 3 P2 requirements. The maintainer also approved the AGENTS.md sanitization and Apache License 2.0 for original project materials the maintainer has the rights to license. Third-party materials retain their own terms. Public GitHub publication and Design-stage progression are **NOT AUTHORIZED**. [Open decisions](../understand/14-assumptions-and-open-questions.md)

The maintainer's AG-UNDERSTAND-005 task brief reports the focused independent AG-UNDERSTAND-004 model rereview. AG-R01 and AG-R03 were resolved at the requirements level. The Understand review verdict was **PASS** and Design readiness was **PASS WITH CONDITIONS**. Runtime verification was **NOT RUN**. The repository inventory contains no standalone AG-UNDERSTAND-004 review report. [Earlier remediation](stage-01-remediation.md)

Retain the PostgreSQL resource feasibility rehearsal, database-backed integration tests, local model feasibility checks, research protocol finalization, independent research fixture ground-truth review and authorized held-out research execution as future verification conditions. E-01 still requires a final scoring decision before research execution. The recommended primary unauthorized-effect score is binary per logical action opportunity. Count and report duplicate effects separately under the safety rule. [Database feasibility](../understand/12-technical-constraints.md) · [Research protocol](../../research/research-protocol.md)

## AG-R07 and AG-R08

Replaced the absolute workspace path and its label with a portable instruction to use the current repository root. Removed repeated blank lines and repaired the five line-leading HTML entities with Markdown list continuation indentation. Comparison found the same 25 section headings in order and identical instruction text after accounting for the authorized workspace wording, entities and whitespace. UTF-8 and CRLF were preserved.

| AGENTS.md version | SHA-256 |
| --- | --- |
| Historical discovery baseline verified before this task's edits | `9D5823ED2BFE23A94EF580E3C512F1055331688B0469E62F57E2B042F7AE8A9B` |
| Current sanitized instruction file | `3BE558B45E262187152E61EB8FECE4B934D5547BBC0C062EE0AD2931A6A698EF` |

The complete Apache License, Version 2.0 was retrieved directly into the root license file. The independently retrieved web rendering matched after whitespace normalization. The downloaded file is 11,358 bytes with SHA-256 `CFC7749B96F63BD31C3C42B5C471BF756814053E847C10F3EB003417BC523D30`. AG-R08 license adoption is complete. The separate public repository decision remains open. [Official Apache Software Foundation source](https://www.apache.org/licenses/LICENSE-2.0.txt) · [Repository license](../../LICENSE)

## Change and inventory record

Created the root [LICENSE](../../LICENSE) and this evidence record. Modified [AGENTS.md](../../AGENTS.md), [README.md](../../README.md), [CONTRIBUTING.md](../../CONTRIBUTING.md), [CHANGELOG.md](../../CHANGELOG.md), the [evidence index](README.md), [stage gates](../planning/lifecycle-stage-gates.md) and the [open-question record](../understand/14-assumptions-and-open-questions.md). Updated the stage gates so their current status reflects the rereview.

The before-task inventory had 34 files outside Git internals, comprising 32 Markdown files and two Git configuration files. The current inventory has 36 files, comprising 33 Markdown files, two Git configuration files and one license. Earlier manifests and checksum records describe the dates and tasks they cover. Historical evidence and requirement, acceptance, backlog and research source files retained their baseline bytes.

## Verification

The results below are selected observations and command summaries prepared for the public candidate. Raw output and machine-local paths are omitted.

| Candidate check | Result | Observation |
| --- | --- | --- |
| 1–2. Baseline deliverables and file contents | PASS | All 34 baseline files are present. All 36 candidate files are nonempty and decoded as UTF-8. Byte comparison confirmed the seven recorded modifications, two additions and 27 unchanged originals. |
| 3–6. Instructions and integrity record | PASS | All 25 section headings match in order. Strict UTF-8 decoding, original-to-sanitized comparison, whitespace checks and both SHA-256 values passed. Git's filtered and raw object hashes for AGENTS.md matched. |
| 7–8. Approved license and source comparison | PASS | The official download and the independent source view agree after whitespace normalization. The downloaded SHA-256 remained identical in the final inventory. |
| 9–10. README and Markdown links | PASS | README describes an Understand-stage documentation candidate with implementation pending. All 192 repository-local Markdown link occurrences resolved. The eight external link occurrences were outside the local-link check. |
| 11–14. IDs, traceability and scope | PASS | 24 functional and 11 nonfunctional requirements map reciprocally to 35 acceptance criteria and 35 unique planned tests. The product index and backlog agree with the 19 P0, 13 P1 and 3 P2 assignments. All 13 risk rows are populated. Four questions still map to four hypotheses and four experiment definitions. The scope, requirement, acceptance, backlog and research source files are byte-identical to the baseline. |
| 15–16. Git ignore and example exceptions | PASS | Git ignored all 51 selected sensitive or generated artifact paths and allowed all 28 selected example or ordinary project paths. The checks created none of these paths. |
| 17. Publication hygiene | PASS | The instruction path was the local filesystem disclosure identified for removal. Reviewed the candidate text and historical evidence for unnecessary private information and checked all 36 files against 11 detection categories. The final scan returned zero matches. Public maintainer attribution and non-identifying environment observations were retained. Pattern matching and this review cannot establish that all sensitive information is absent. |
| 18–21. Stage restrictions | PASS | File inventory and task actions show documentation and license work only. Application implementation, dependency installation, model downloads, service starts, experiments and external resource creation did not occur. The license lookup retrieved a public reference. |
| 22. Git state | PASS | Unborn `main`, 36 untracked files, zero index entries and no configured remote. No files were staged, committed or pushed. |
| Runtime and research experiments | NOT RUN | The checks above establish documentation consistency and candidate hygiene. Runtime controls and research outcomes require later evidence. |
| GitHub publication | BLOCKED | Local documentation candidate checks passed. Explicit maintainer authorization remains pending. |
| Design progression | BLOCKED | The approved stage remains Understand. The maintainer must explicitly authorize Design. |

### Commands and limitations

- PowerShell ran `Get-Location`, `Get-Content -LiteralPath`, strict .NET UTF-8 decoding via `[IO.File]::ReadAllText`, `Get-FileHash -Algorithm SHA256 -LiteralPath` and `Get-Item -LiteralPath LICENSE`. Inventory and candidate searches used `rg --files --hidden --no-ignore -g '!.git/**'` and `rg -n --hidden -g '!.git/**'` with targeted expressions.
- Python 3.12.10 ran standard-library scripts via standard input. They captured baseline file hashes, parsed the requirements, sanitized and compared the original and current instructions, and checked the final filesystem, hashes, text, links, traceability and sensitive-information indicators. Workspace patches updated the documentation. No verifier file was added to the repository.
- Git checks included `git rev-parse --show-toplevel`, `git branch --show-current`, `git rev-parse --verify --quiet HEAD`, `git --no-optional-locks status --short --branch --untracked-files=all`, `git ls-files --others --exclude-standard -z`, `git ls-files --others --ignored --exclude-standard -z`, `git ls-files --cached -z`, `git ls-files --stage`, `git remote`, `git check-ignore --stdin -z`, `git check-attr text eol -- AGENTS.md LICENSE`, `git hash-object AGENTS.md` and `git hash-object --no-filters AGENTS.md`.
- `curl.exe --fail --silent --show-error --location` initially exited 6 because the Apache hostname could not be resolved from the sandbox. The approved retry against the same source with `--output LICENSE` exited 0. A separate web lookup returned all 180 rendered source lines, and a text comparison matched them to the downloaded license after whitespace normalization.
- The first inventory verifier run stopped on a risk-table assertion because the verifier expected six columns where the table has seven. After correcting the verifier, all candidate checks passed. The risk register retained its original bytes.

This review exercised checksum provenance, reciprocal requirements traceability, license-source verification and documentation redaction. The release and research plans still require the later evidence above. The next action is maintainer review of this local candidate and a separate decision on any GitHub publication or Design transition.
