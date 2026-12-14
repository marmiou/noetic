# Noetic

Noetic is a Python-based framework for testing prompt-injection resistance in LLM-powered applications.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)

## Setup

Install uv, then sync the project and its development tools:

```bash
uv sync --all-groups
```

This installs Noetic in the project's managed environment and installs the tools declared in `pyproject.toml`. Commit the generated `uv.lock` to keep dependency resolution reproducible.

## Usage

```bash
uv run noetic --version
# or
uv run python -m noetic --version
```

## Development checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

Apply formatting with `uv run ruff format .`.

Install the Git hooks with:

```bash
uv run pre-commit install
```

Update dependencies deliberately with `uv lock --upgrade`, review the resulting `uv.lock`, and commit it with the dependency changes.
