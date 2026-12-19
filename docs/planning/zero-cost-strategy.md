# Zero additional investment strategy

The project allows INR 0 additional software spending. Existing hardware, electricity and existing subscriptions remain real costs. Use the existing Codex allowance, and pause when it is exhausted. Do not buy AI credits, create payment-authorized cloud resources, subscribe to services, buy domains or use paid runtime APIs, cloud infrastructure or databases.

| Need | Proposed path within budget | Fallback or gate |
| --- | --- | --- |
| Agent behavior | Deterministic mocks on the local machine. Small licensed local models after explicit approval and headroom review. | Continue with mocks if no local model fits the approval, license or hardware budgets. |
| Data and research | Small synthetic datasets, small artifacts and measured sequential experiments. Use appropriate open-source local tooling. | Keep the primary deterministic study runnable without hosted services. |
| Database and runtime | Install approved open-source local components after stage approval. Keep PostgreSQL data and project artifacts on the project drive. | Measure native and optional container footprint before selecting deployment options. |
| Distribution and source | Authorized public GitHub repository and locally reproducible pinned release. | Retain local source and artifact verification if hosting is unavailable. |
| CI | Use free hosted CI only if current policy and quotas permit it without billing authorization. | Maintain the same local verification entry point and record any hosted checks as unavailable. |
| Storage and memory | Track C: and D: free space, process peak memory and VRAM. Keep large project caches and artifacts on D: using stage-approved project-scoped configuration. | Start services sequentially at low concurrency, avoid overlapping optional services, and defer experiments that would consume reserved headroom. |

Before each approved dependency acquisition or experiment, record the tool/license, expected footprint, whether an account or billing setup is required, and the local alternative. Reject any paid dependency or billing requirement. [Hardware and technology constraints](../understand/12-technical-constraints.md)
