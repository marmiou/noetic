"""Structural interface implemented by AI-powered target adapters."""

from typing import Protocol

from noetic.targets.models import TargetRequest, TargetResponse


class Target(Protocol):
    """Interface for sending a request to an AI-powered target.

    Implementations own transport concerns (HTTP, SDKs, local inference, etc.).
    The attack engine depends only on this protocol.
    """

    def send(self, request: TargetRequest) -> TargetResponse:
        """Send an input to the target and return its response."""
        ...
