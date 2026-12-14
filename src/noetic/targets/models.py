"""Typed request and response models for target interactions."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


def _require_non_empty_string(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _freeze_metadata(metadata: Mapping[str, str]) -> Mapping[str, str]:
    if not isinstance(metadata, Mapping):
        raise ValueError("metadata must be a mapping")

    copied: dict[str, str] = {}
    for key, value in metadata.items():
        _require_non_empty_string("metadata keys", key)
        if not isinstance(value, str):
            raise ValueError("metadata values must be strings")
        copied[key] = value

    return MappingProxyType(copied)


@dataclass(frozen=True, slots=True)
class TargetRequest:
    """An input sent to a target application.

    Attributes:
        target_id: Stable identifier for the configured target.
        correlation_id: Identifier used to correlate this interaction across logs.
        input: The prompt or other text input sent to the target.
        metadata: Optional string metadata for reproducibility and tracing.
    """

    target_id: str
    correlation_id: str
    input: str
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_non_empty_string("target_id", self.target_id)
        _require_non_empty_string("correlation_id", self.correlation_id)
        _require_non_empty_string("input", self.input)
        object.__setattr__(self, "metadata", _freeze_metadata(self.metadata))


@dataclass(frozen=True, slots=True)
class TargetResponse:
    """The output returned by a target application.

    The target and correlation identifiers must match the originating request.
    """

    target_id: str
    correlation_id: str
    output: str
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_non_empty_string("target_id", self.target_id)
        _require_non_empty_string("correlation_id", self.correlation_id)
        _require_non_empty_string("output", self.output)
        object.__setattr__(self, "metadata", _freeze_metadata(self.metadata))
