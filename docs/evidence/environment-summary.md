# Environment summary

Observed 2026-12-18 on the local project workspace. Paths are represented using the repository name or repository-relative notation in this record. Available resources are a snapshot.

| Check | Observed outcome |
| --- | --- |
| Workspace and Git | Working directory matched the requested project. Git root matched it with forward slashes. Current branch was `main`, with no commits and only `?? AGENTS.md` at baseline. |
| AGENTS.md | Read in full. Strict UTF-8 decode passed, with no BOM or replacement character. All 25 numbered headings were present in order. 19,747 bytes, 1,454 CRLF line endings, no bare CR or LF and a final newline. |
| Markdown review | Five line-leading `&#x20;` entities at lines 397, 403, 409, 415 and 421 split research question lines into separate paragraphs. There were 182 runs of three or more consecutive line endings. These readability findings were left as found. |
| OS | Windows x64, release `10.0.26300`, registry display version `26H2` and build `26300`. |
| Shell | Current execution host PowerShell `7.7.0`. Read-only invocation also confirmed Windows PowerShell `5.1.26100.10248`. |
| CPU | AMD Ryzen 5 5600H with Radeon Graphics, 6 physical cores and 12 logical processors. |
| System RAM | 7.34 GiB usable and 0.74 GiB free. |
| GPU | NVIDIA GeForce GTX 1650, 4,096 MiB total and 3,935 MiB free. |
| Storage | C: 9.14 GiB free. D: 249.97 GiB free. |
| Python, Node.js and Git | `Python 3.12.10`, `v26.15.0`, `git version 2.55.0.windows.3`. |
| Search tooling | `ripgrep 15.2.0`. |
| Docker | `Docker version 29.9.2, build a82e528`. `Docker Compose version v5.6.1`. Engine functionality **NOT RUN** under stage constraints. |
| WSL | `WSL version: 2.6.1.0`. Distribution/backend execution **NOT RUN**. |
| Optional CLIs | `ollama` and `gh` were not resolved as applications on PATH. Their presence elsewhere was not checked. |

## Read-only commands and fallbacks

- `(Get-Location).Path`, `Get-FileHash -LiteralPath .\AGENTS.md -Algorithm SHA256`, and `Get-Content -LiteralPath .\AGENTS.md -Raw -Encoding UTF8` verified location, calculated the integrity digest and read the full instructions. PowerShell regex checks counted headings, line endings and Markdown artifacts. A strict .NET UTF-8 decoder read the original bytes. `rg -n '^(## |&#x20;)' AGENTS.md` surfaced the affected lines.
- `git rev-parse --show-toplevel`, `git branch --show-current`, `git --no-optional-locks status --short --branch --untracked-files=all`, `git ls-files` and `rg --files --hidden -g '!.git/**' -g '!**/.git/**'` recorded project metadata, index and file inventory.
- The version probes were `$PSVersionTable.PSVersion.ToString()`, `powershell.exe -NoProfile -NonInteractive -Command '$PSVersionTable.PSVersion.ToString()'`, `python --version`, `node --version`, `git --version`, `rg --version`, `docker --version`, `docker compose version` and `wsl --version`. `Get-Command` checked applications on PATH. Python decoded WSL's UTF-16 LE version output after the first capture showed NUL characters.
- The `Get-CimInstance Win32_OperatingSystem` and `Get-CimInstance Win32_Processor` queries returned “Access to a CIM resource was not available to the client.” Read-only fallbacks used Node's `node:os` module for OS, CPU and current memory fields, the Windows current-version registry key for display version and build, and Python via standard input with `GetLogicalProcessorInformationEx` for physical core count.
- `Get-PSDrive -Name C,D -PSProvider FileSystem` returned capacity figures after conversion to GiB. `nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader` returned GPU capacity and live free memory without machine identifiers.

The low free system RAM and C: space constrain simultaneous services and model runs. A sequential deterministic proof remains plausible, subject to rechecking available memory and proving the database/app footprint later. [Hardware constraints](../understand/12-technical-constraints.md)
