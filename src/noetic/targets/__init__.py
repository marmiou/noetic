"""Target contracts for connecting Noetic to AI-powered applications."""

from noetic.targets.models import TargetRequest, TargetResponse
from noetic.targets.protocol import Target

__all__ = ["Target", "TargetRequest", "TargetResponse"]
