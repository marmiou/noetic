# Noetic

Noetic is an early-stage Python project for building focused, repeatable security assessments of LLM-powered applications on top of [Microsoft PyRIT](https://github.com/Azure/PyRIT).

PyRIT is the red-teaming engine. Noetic should add only the small amount of project-specific workflow or assessment functionality that proves useful in real experiments. It is not intended to be a second attack-execution framework.

> **Project status:** The PyRIT integration is not implemented yet. The architecture review selected PyRIT **v1.2.1** for the first integration. The decisions below describe the intended integration; they are not claims about shipped functionality.

## Architecture

~~~mermaid
flowchart TD
    USER[Assessment workflow]
    NOETIC[Noetic — thin integration / workflow glue]
    PYRIT[Microsoft PyRIT — targets, attacks, scoring, memory, results]
    APP[Application or model under test]

    USER --> NOETIC
    NOETIC --> PYRIT
    PYRIT <--> APP
~~~

### Responsibility boundaries

| Area | Owner | Noetic's role |
| --- | --- | --- |
| Targets and provider integrations | PyRIT | Select and configure a supported target. Add a custom target only for a demonstrated gap. |
| Attack techniques, executors and orchestration | PyRIT | Compose existing capabilities into a focused assessment. Do not build another runner. |
| Seeds, datasets and converters | PyRIT | Reuse native representations and supported datasets/converters. |
| Scorers and evaluation | PyRIT | Preserve scorer outputs and provenance. Do not create a parallel scorer framework. |
| Conversation memory and raw execution evidence | PyRIT | Keep original evidence available; do not duplicate conversation storage. |
| Scenario configuration and execution | PyRIT | Reuse native scenarios and configuration. |
| Analytics and comparisons | PyRIT | Use native analytics first. Add cross-run behavior only if a real workflow exposes a gap. |
| Findings and output | PyRIT initially | Use native result views and finding exports. A Noetic report is not justified yet. |
| Project-specific assessment workflow | Noetic, if needed | Add thin glue only where it materially improves repeatability or usability. |

## Architecture decisions

### PyRIT version

The first integration will pin **PyRIT v1.2.1**. This release supports Python 3.11–3.14, which is compatible with Noetic's current Python 3.11+ requirement. The dependency will be added in [issue #21](https://github.com/marmiou/noetic/issues/21), not as part of this documentation review.

### First target: Ollama

Use PyRIT's existing **OpenAIChatTarget** and built-in **ollama** target configuration. PyRIT already supports Ollama's OpenAI-compatible endpoint:

- Endpoint: http://127.0.0.1:11434/v1
- Model: the locally installed Ollama model name
- API key: not required by PyRIT's Ollama target configuration

No Noetic-specific Ollama adapter or generic HTTP transport is needed.

Ollama is a local model endpoint, not an agent application. It is suitable for the first controlled direct-prompt experiment, but it cannot demonstrate indirect prompt injection through retrieved content or tool-permission boundaries.

### First integration path

Use the **PyRIT Python API** for the first experiment. PyRIT's **pyrit_scan** CLI is available, but it is a thin client that communicates with a PyRIT backend server. Introducing that server workflow is unnecessary for one small integration proof.

The first experiment should:

1. Configure the local Ollama target using PyRIT's supported target mechanism.
2. Initialize PyRIT memory using its native in-memory or SQLite option, as appropriate.
3. Run one small, controlled direct-prompt attack using a PyRIT attack/technique.
4. Preserve the original conversation, attack result, scorer output (if used), and target/model provenance.
5. Inspect the result before deciding whether Noetic needs any additional result representation.

Noetic should not implement its own target, attack runner, scenario loader, scorer, memory store, or report generator for this workflow.

### Configuration, memory and results

Reuse PyRIT's configuration and initialization mechanisms, including its **.pyrit_conf** configuration and native memory backends. Do not create a second configuration format or evidence database unless a concrete requirement cannot be met.

PyRIT provides native scenario and technique configuration, scorers, result analytics (including paired outcome analysis), and findings workflows. CoPyRIT supports review of assessments and export of findings to Word or Markdown. These capabilities are the starting point; they do not imply that every future Noetic reporting requirement is already solved.

Preserve PyRIT's original evidence and provenance. Any future Noetic summary must link back to its source evidence. Missing, ambiguous, or insufficient evidence must remain inconclusive rather than being silently treated as a pass.

### Later agentic target

Evaluate an application such as [OWASP Agentic AI GOAT](https://github.com/OWASP/agentic-ai) as a later integration. It is a better fit for indirect prompt injection and tool-use testing, but it is not a prerequisite for the first Ollama experiment.

## Existing Noetic code

The initial Noetic-owned **Target**, **TargetRequest**, and **TargetResponse** contract duplicates responsibilities already represented by PyRIT's target and message APIs. It has no role in the selected integration path and should be retired as part of the PyRIT integration work.

The generic HTTP adapter proposal was closed without merging because it duplicated functionality that should first be sought in PyRIT. See [PR #30](https://github.com/marmiou/noetic/pull/30).

## What Noetic may add later

Do not build an assessment-result envelope, custom metrics, baseline comparison, risk model, taxonomy, or report speculatively.

- [Issue #7](https://github.com/marmiou/noetic/issues/7) decides whether a small Noetic evidence envelope is useful after real PyRIT results exist.
- [Issue #8](https://github.com/marmiou/noetic/issues/8) covers practical experiments after the first integration.
- [Issue #20](https://github.com/marmiou/noetic/issues/20) covers threat taxonomy and framework mappings after the experiments establish meaningful coverage.
- [Issues #26](https://github.com/marmiou/noetic/issues/26) and [#27](https://github.com/marmiou/noetic/issues/27) remain deferred until there are validated findings and a stable evidence model.

Previously proposed custom scoring, metrics, comparison, and report tasks are closed. Reopen or replace one only when a real workflow demonstrates a specific gap in PyRIT.

## Requirements

- Python 3.11 or newer (PyRIT v1.2.1 supports Python 3.11–3.14)
- [uv](https://docs.astral.sh/uv/)

## Setup

Install uv, then sync the project and its development tools:

~~~bash
uv sync --all-groups
~~~

PyRIT is not yet a project dependency. It will be pinned when [issue #21](https://github.com/marmiou/noetic/issues/21) is implemented.

## Usage

The current CLI is limited to the project bootstrap command:

~~~bash
uv run noetic --version
# or
uv run python -m noetic --version
~~~

A PyRIT-backed workflow will be documented when the integration is implemented.

## Development checks

~~~bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
~~~

Apply formatting with:

~~~bash
uv run ruff format .
~~~

Install the Git hooks with:

~~~bash
uv run pre-commit install
~~~

Update dependencies deliberately with uv lock --upgrade, review the resulting uv.lock, and commit it with the dependency changes.
