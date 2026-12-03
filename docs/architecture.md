# CodeGuard Architecture

```mermaid
flowchart TD
    A[Python Project] --> CLI[CodeGuard CLI]
    CLI --> B

    subgraph Workflow["LangGraph Workflow"]
        B[Bug Agent] --> Q[Quality Agent]
        Q --> D[Deduplication]
        D --> R[Review Agent]
        R --> C{Revision needed?}
        C -->|Yes, budget available| V[Revision]
        V --> D
    end

    C -->|No or limit reached| F[Report Builder]
    F --> J[JSON Report]
    F --> M[Markdown Report]

    B -.-> T[File / AST / Ruff Tools]
    Q -.-> T
    R -.-> E[Evidence Validator]
    R -.-> RV[Ruff Validator]

    B -.-> L[Ollama / Qwen3 4B]
    Q -.-> L
    R -.-> L
    V -.-> L

    L --> GPU[Intel Arc / Vulkan]
```