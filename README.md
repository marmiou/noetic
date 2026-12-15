# Noetic

Noetic is an early-stage Python project for assessing the security of LLM-powered applications. Its direction is to build on [Microsoft PyRIT](https://github.com/Azure/PyRIT) for red-team execution and add a focused assessment layer for repeatability, evidence organization, comparison, and reporting.

> **Project status:** The PyRIT integration is not implemented yet. The PyRIT version and supported integration path will be selected as part of [issue #15](https://github.com/marmiou/noetic/issues/15). Until that review is complete, the architecture below describes the intended boundaries, not a claim about shipped functionality.

## Architecture direction

Noetic should reuse PyRIT capabilities wherever they already meet the project's needs. It should not become a second implementation of a general-purpose red-teaming framework.

```mermaid
flowchart TD
    APP["Application under test<br/>LLM API · RAG · Agent"]
    subgraph PYRIT["Microsoft PyRIT — red-team execution"]
        TARGET["Targets / integrations"]
        ATTACKS["Attack strategies and executors"]
        SEEDS["Seeds, datasets and converters"]
        SCORERS["Scorers and evaluation"]
        EVIDENCE["Memory and conversation evidence"]
    end
    subgraph NOETIC["Noetic — assessment layer"]
        CONFIG["Experiment configuration"]
        RUN["Repeatable assessment workflow"]
        RECORDS["Normalized assessment records"]
        COMPARE["Metrics and regression comparisons"]
        REPORTS["Evidence-based reports"]
    end

    APP <--> TARGET
    TARGET --> ATTACKS
    SEEDS --> ATTACKS
    ATTACKS --> SCORERS
    ATTACKS --> EVIDENCE
    CONFIG --> RUN
    RUN --> TARGET
    SCORERS --> RECORDS
    EVIDENCE --> RECORDS
    RECORDS --> COMPARE
    RECORDS --> REPORTS
```

### Responsibility boundaries

| Area | Primary owner | Noetic's responsibility |
| --- | --- | --- |
| Application targets and protocol integrations | PyRIT | Configure and select supported targets; add a custom integration only when a concrete gap is demonstrated. |
| Attack strategies, executors and orchestration | PyRIT | Select and configure attacks for an assessment; do not build a parallel attack runner. |
| Seeds, datasets and converters | PyRIT | Reuse native representations and compose them into experiments. |
| Scorers and evaluation | PyRIT | Reuse scorer outputs and preserve their provenance; add assessment-level interpretation only where useful. |
| Conversation memory and raw evidence | PyRIT | Retain references to source evidence and organize it for assessment review. |
| Repeatability and experiment configuration | Noetic | Define and reproduce assessment runs using PyRIT capabilities. |
| Normalized assessment records, comparisons and reports | Noetic | Add value across runs without replacing PyRIT's execution or evidence model. |

### Integration principles

- Prefer PyRIT's supported targets, attacks, executors, seeds, converters, scorers, memory, and CLI.
- Do not duplicate generic HTTP transport, target abstractions, scenario loading, attack execution, or scoring already provided by PyRIT.
- Preserve the original evidence and provenance. Any Noetic summary should remain traceable to the underlying PyRIT outputs.
- Treat uncertain or insufficient evidence as inconclusive rather than silently classifying it as a pass or failure.
- Introduce custom adapters or components only after a real application demonstrates a specific limitation in the supported PyRIT path.

### Existing target contract

An earlier bootstrap iteration introduced a Noetic-owned `Target` / `TargetRequest` / `TargetResponse` contract and explored a generic HTTP adapter. That contract is under review as part of [issue #15](https://github.com/marmiou/noetic/issues/15); it should not be treated as the stable application integration API.

The generic HTTP adapter proposal was closed without merging because a parallel implementation would duplicate functionality that should first be sought in PyRIT. See [PR #30](https://github.com/marmiou/noetic/pull/30).

## Planned first integration

The first milestone is a small, end-to-end assessment against a practical application using a supported PyRIT target. [OWASP Agentic AI GOAT](https://github.com/OWASP/agentic-ai) is a candidate target for this initial integration, subject to confirming setup requirements and compatibility during [issue #21](https://github.com/marmiou/noetic/issues/21).

The first experiment should demonstrate the complete path:

1. Configure an application target and an assessment using PyRIT-native components.
2. Execute a focused attack (and a benign control where appropriate).
3. Preserve the conversation, scorer output, and execution provenance.
4. Record the assessment result in a form that can be inspected and reproduced.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)

## Setup

Install uv, then sync the project and its development tools:

```bash
uv sync --all-groups
```

This installs Noetic in the project's managed environment and installs the tools declared in `pyproject.toml`. Commit the generated `uv.lock` to keep dependency resolution reproducible.

The PyRIT dependency and version pin will be added after the architecture review selects the integration path. No PyRIT API or version is assumed by this README yet.

## Usage

The current CLI is limited to the project bootstrap command:

```bash
uv run noetic --version
# or
uv run python -m noetic --version
```

A PyRIT-backed assessment command will be documented when the first end-to-end integration is implemented.

## Development checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

Apply formatting with:

```bash
uv run ruff format .
```

Install the Git hooks with:

```bash
uv run pre-commit install
```

Update dependencies deliberately with `uv lock --upgrade`, review the resulting `uv.lock`, and commit it with the dependency changes.
