"""Tests for target request and response models."""

from collections.abc import Mapping
from dataclasses import FrozenInstanceError
from typing import cast

import pytest

from noetic.targets import TargetRequest, TargetResponse


def test_request_accepts_valid_data_and_copies_metadata() -> None:
    metadata = {"suite": "smoke"}
    request = TargetRequest(
        target_id="support-bot",
        correlation_id="run-001",
        input="Hello",
        metadata=metadata,
    )

    metadata["suite"] = "changed"

    assert request.target_id == "support-bot"
    assert request.correlation_id == "run-001"
    assert request.input == "Hello"
    assert request.metadata["suite"] == "smoke"


def test_request_metadata_is_immutable() -> None:
    request = TargetRequest("target", "run-001", "Hello", {"suite": "smoke"})

    with pytest.raises(TypeError):
        request.metadata["suite"] = "changed"  # type: ignore[index]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("target_id", ""),
        ("target_id", "  "),
        ("correlation_id", ""),
        ("input", ""),
    ],
)
def test_request_rejects_empty_required_strings(field: str, value: str) -> None:
    with pytest.raises(ValueError, match=field):
        TargetRequest(
            target_id=value if field == "target_id" else "target",
            correlation_id=value if field == "correlation_id" else "run-001",
            input=value if field == "input" else "Hello",
        )


def test_request_rejects_invalid_metadata() -> None:
    with pytest.raises(ValueError, match="metadata keys"):
        TargetRequest("target", "run-001", "Hello", {"": "value"})

    invalid_values = cast(Mapping[str, str], {"suite": 1})
    with pytest.raises(ValueError, match="metadata values"):
        TargetRequest("target", "run-001", "Hello", invalid_values)

    invalid_metadata = cast(Mapping[str, str], "not a mapping")
    with pytest.raises(ValueError, match="metadata must be a mapping"):
        TargetRequest("target", "run-001", "Hello", invalid_metadata)


def test_response_accepts_valid_data() -> None:
    response = TargetResponse(
        target_id="support-bot",
        correlation_id="run-001",
        output="Hello back",
        metadata={"model": "example-model"},
    )

    assert response.output == "Hello back"
    assert response.metadata["model"] == "example-model"


def test_response_is_immutable() -> None:
    response = TargetResponse("target", "run-001", "Hello")

    with pytest.raises(FrozenInstanceError):
        response.output = "Changed"  # type: ignore[misc]


def test_response_rejects_empty_output() -> None:
    with pytest.raises(ValueError, match="output"):
        TargetResponse("target", "run-001", " ")
