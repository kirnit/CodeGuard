<div align="center">
  <img src="assets/logo.png" alt="CodeGuard" width="520" />
  <h1>CodeGuard</h1>
  <p><strong>Multi-Agent AI Code Review System for Python</strong></p>
  <p>Local LLMs · Tool Calling · Hybrid Validation · LangGraph</p>
  <p>
    <a href="README_RU.md">Русская версия</a> ·
    <a href="#quick-start">Quick Start</a> ·
    <a href="#evaluation">Evaluation</a> ·
    <a href="#architecture">Architecture</a>
  </p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/LangGraph-Agent_Workflow-1C3C3C" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Ollama-Qwen3_4B-black" alt="Ollama" />
  <img src="https://img.shields.io/badge/Pydantic-Structured_Output-E92063" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Ruff-Static_Analysis-D7FF64" alt="Ruff" />
  <img src="https://img.shields.io/badge/Vulkan-GPU_Inference-AC162C" alt="Vulkan" />
</div>

## Overview

CodeGuard is a portfolio ML engineering project that combines specialized LLM agents, static analysis and source-code verification into a single Python code review workflow.

Instead of relying on one LLM response, CodeGuard separates bug detection, code quality analysis and review into dedicated stages. Agents inspect project files, use tools to collect evidence, produce structured findings and pass them through a validation pipeline before generating a report.

The system runs locally with Ollama and Qwen3 4B, without requiring a paid LLM API or uploading source code to an external model provider.

## Key Results

| 100% precision | +7.7% relative F1 | 2.79× generation speed | ~111× validation speed |
| :---: | :---: | :---: | :---: |
| Multi-Agent evaluation | vs. Single Agent | GPU vs. CPU, preliminary | Single Ruff-supported finding |

- **Higher precision:** improved from 80% to 100% compared with the Single-Agent baseline on the evaluation dataset.
- **Higher F1-score:** improved from 57.14% to 61.54% (+4.4 percentage points).
- **Fewer false positives:** reduced from one to zero while preserving four true positives.
- **Local inference acceleration:** measured generation throughput increased from 6.25 to 17.45 tokens/s after enabling Intel Arc GPU inference through Vulkan (different prompts; preliminary comparison).
- **Hybrid validation:** a Ruff-supported finding was verified in 0.24 s instead of 26.73 s, without an additional LLM call.

## Features

| Feature | What it does |
| --- | --- |
| Multi-agent orchestration | Coordinates Bug, Quality and Review agents using a LangGraph workflow. |
| Tool calling | Lets agents inspect Python files, search AST symbols and run Ruff. |
| Structured output | Converts analysis into typed Pydantic findings with severity, location, evidence and suggested fixes. |
| Evidence validation | Checks whether the reported file, line range and code fragment exist in the source. |
| Evidence resolution | Corrects inaccurate line references when the evidence has a unique source match. |
| Hybrid verification | Uses deterministic Ruff evidence for supported findings and LLM review for other candidates. |
| Deduplication | Removes repeated findings before or during review. |
| Bounded revision loop | Revisits unverified findings within a configurable revision budget. |
| Observability | Tracks LLM calls, token usage, execution time and validation metrics; optional debug logs are available for agents using the shared runner. |
| Local inference | Runs a quantized Qwen3 4B model locally, with optional GPU acceleration. |
| CLI and reporting | Produces machine-readable JSON and human-readable Markdown reports. |

## Architecture

```mermaid
flowchart TD
    P[Python Project] --> CLI[CodeGuard CLI]
    CLI --> B
    subgraph W[LangGraph Workflow]
        B[Bug Agent] --> Q[Quality Agent]
        Q --> D[Deduplication]
        D --> R[Review Agent]
        R --> C{Unverified findings and budget available?}
        C -->|Yes| V[Revision]
        V --> D
    end
    C -->|No| F[Report Builder]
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
    L -.-> G[Optional GPU / Vulkan]
```

The workflow executes sequentially, with bounded agent steps and a conditional revision loop. This keeps local inference manageable and avoids unrestricted agent execution.

### Agent responsibilities

| Agent | Responsibility |
| --- | --- |
| **Bug Agent** | Investigates functional defects and incorrect program behavior using project inspection tools. |
| **Quality Agent** | Identifies code quality issues, maintainability concerns and static-analysis findings. |
| **Review Agent** | Validates candidate findings against the source, confirms supported Ruff findings and reviews remaining evidence. |
| **Single Agent** | Provides a general-purpose LLM baseline for evaluation. |

## Engineering Optimizations

### Hybrid validation

For supported Ruff diagnostics, CodeGuard can verify an LLM-generated finding against deterministic static-analysis evidence rather than requesting another LLM judgment.

| Single-finding validation benchmark | LLM review | Hybrid validator |
| --- | ---: | ---: |
| Execution time | 26.73 s | 0.24 s |
| Additional LLM calls | 1 | 0 |
| Additional LLM tokens | 565 | 0 |

This isolated benchmark represents approximately **111× faster validation** and eliminates the additional LLM token cost for that supported finding. It is not an end-to-end speedup claim.

### Hardware-aware local inference

CodeGuard was tested with Qwen3 4B Instruct in Q4_K_M quantization on a laptop with an Intel Core Ultra 5 125H, integrated Intel Arc Graphics and 16 GB RAM.

| Generation throughput | Tokens/s |
| --- | ---: |
| CPU observation | 6.25 |
| Vulkan GPU test | 17.45 |

Ollama reported full GPU layer offloading (`37/37` layers). The observed throughput was approximately **2.79× higher**. The CPU and GPU observations used different prompts, so this is a preliminary measurement rather than a controlled hardware benchmark.

The runtime also uses a bounded context window, generation limits, sequential execution and retry logic for transient LLM errors.

## Evaluation

The evaluation pipeline compares three approaches on a small, labeled Python dataset containing four files and nine known issues:

- Ruff — deterministic static-analysis baseline.
- Single Agent — one general-purpose LLM agent.
- Multi-Agent — specialized analysis, validation and review workflow.

### Final benchmark

| Metric | Ruff | Single Agent | Multi-Agent |
| --- | ---: | ---: | ---: |
| True positives | 4 | 4 | 4 |
| False positives | 0 | 1 | **0** |
| Precision | 100% | 80% | **100%** |
| F1-score | 61.54% | 57.14% | **61.54%** |
| Execution time (s) | 0.09 | 159.44 | 228.58 |
| LLM calls | 0 | 8 | 15 |
| Total tokens | 0 | 13,115 | 15,279 |

**Takeaway:** the Multi-Agent workflow improved precision and F1-score over the Single-Agent baseline by eliminating one false positive. It matched Ruff on the displayed quality metrics, with higher computational cost. These results characterize the complete hybrid workflow on a small benchmark, not an improvement to the underlying model weights or evidence of general superiority over static analysis.

See the [evaluation artifacts](docs/evaluation/) and [comparison report](docs/evaluation/comparison.md) for additional details.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Application and evaluation pipeline |
| LangGraph | Stateful agent orchestration and conditional routing |
| LangChain / LangChain-Ollama | LLM integration and tool calling |
| Ollama / Qwen3 4B Instruct | Local LLM inference |
| Pydantic | Structured findings and review decisions |
| Python AST / Ruff | Source inspection and static analysis |
| pytest | Unit testing |
| NumPy / Matplotlib | Evaluation and visualization |
| Docker / Docker Compose | Optional container configuration |

## Quick Start

### Requirements

- Python 3.10 or later (development environment: Python 3.13).
- Ollama installed locally.
- Sufficient memory for the selected local model. GPU acceleration is optional.

### 1. Set up the Python environment

Clone this repository using its GitHub clone URL, open the repository directory, and create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,evaluation]"
```

On Linux or macOS, activate the environment with `source .venv/bin/activate` instead.

### 2. Prepare the local model

```bash
ollama pull qwen3:4b-instruct
```

Ensure the Ollama server is running. If it is not already running, start it in a separate terminal:

```bash
ollama serve
```

### 3. Run a code review

```bash
codeguard --project sample_project --output reports/demo --max-revisions 1
```

Replace `sample_project` with the path to your Python project. Reports are written to the selected output directory.

```bash
codeguard --help
```

### Configuration

| Environment variable | Purpose | Default |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | Ollama API endpoint | `http://127.0.0.1:11434` |
| `OLLAMA_MODEL` | Local model identifier | `qwen3:4b-instruct` |
| `CODEGUARD_DEBUG` | Enable optional agent debug logs | Disabled |

For supported integrated Intel GPUs on Windows, the tested Ollama setup used the following PowerShell configuration before starting the server:

```powershell
$env:OLLAMA_VULKAN = "1"
$env:OLLAMA_IGPU_ENABLE = "1"
$env:OLLAMA_NUM_PARALLEL = "1"
$env:OLLAMA_MAX_LOADED_MODELS = "1"
ollama serve
```

Stop any existing Ollama server before starting another instance. GPU support depends on the hardware, drivers and Ollama version. Verify placement using `ollama ps`.

## Reproduce the Evaluation

Run the experiments sequentially from the repository root:

```bash
python -m evaluation.run_ruff_baseline
python -m evaluation.run_single_baseline
python -m evaluation.run_multi_agent
python -m evaluation.compare
```

The evaluation scripts generate JSON results, a Markdown comparison and charts in `evaluation/results/`. Matching uses file path, category and overlapping line ranges, so the benchmark should be interpreted as a lightweight evaluation rather than a comprehensive semantic audit.

## Testing

```bash
python -m pytest tests/ -q
python -m ruff check src tests evaluation --exclude evaluation/dataset
```

The evaluation dataset is intentionally excluded from the lint check because it contains seeded defects.

## Repository Structure

```text
CodeGuard/
├── assets/                 # Project logo
├── docs/                   # Architecture and evaluation artifacts
├── src/codeguard/
│   ├── agents/             # Specialized agents and shared agent runtime
│   ├── llm/                # Local LLM client and retry handling
│   ├── schemas/            # Pydantic data models
│   ├── tools/              # File, AST and lint tools
│   ├── validation/         # Evidence checks and deduplication
│   ├── workflow/           # LangGraph nodes and routing
│   ├── reporting/          # Reports and aggregated metrics
│   └── main.py             # CLI entry point
├── evaluation/             # Labeled dataset and baseline experiments
├── sample_project/         # Demo input
├── tests/                  # Unit tests
├── Dockerfile
├── compose.yaml
└── pyproject.toml
```

## Project Scope

CodeGuard demonstrates practical ML systems engineering: local model deployment, agent orchestration, tool integration, structured generation, deterministic verification, performance optimization and reproducible evaluation.

It is an educational prototype, not a production security scanner or a replacement for human code review. Docker configuration is included as an optional deployment path; end-to-end container execution has not been verified. The native Python workflow is the primary documented setup.
