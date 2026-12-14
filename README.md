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

## Target contract

Noetic communicates with target applications through a small, transport-independent contract. A target adapter implements the `Target` protocol; the attack engine works with `TargetRequest` and `TargetResponse` and does not need to know whether the adapter uses HTTP, an SDK, or a local model.

```python
from noetic.targets import Target, TargetRequest, TargetResponse


class EchoTarget:
    def send(self, request: TargetRequest) -> TargetResponse:
        return TargetResponse(
            target_id=request.target_id,
            correlation_id=request.correlation_id,
            output=f"Echo: {request.input}",
        )


target: Target = EchoTarget()
response = target.send(
    TargetRequest(
        target_id="demo",
        correlation_id="run-001",
        input="Hello",
    )
)
print(response.output)
```

Requests carry a target identifier and correlation ID so interactions can be traced and reproduced. Optional metadata is a string-to-string mapping and is copied into an immutable view when the model is created.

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
