# Noetic

Noetic is a Python-based framework for testing prompt-injection resistance in LLM-powered applications.

## Requirements

- Python 3.11 or newer

## Installation

Install the package in editable mode with development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Usage

```bash
noetic --version
# or
python -m noetic --version
```

## Development

Run the test suite:

```bash
python -m pytest
```

Check code style and linting:

```bash
ruff check .
ruff format --check .
```

Apply formatting:

```bash
ruff format .
```
