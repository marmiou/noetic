"""Target contracts and built-in target adapters."""

from noetic.targets.http import (
    HttpTargetAdapter,
    HttpTargetConfig,
    HttpTargetError,
    HttpTargetHTTPError,
    HttpTargetResponseError,
    HttpTargetTimeoutError,
)
from noetic.targets.models import TargetRequest, TargetResponse
from noetic.targets.protocol import Target

__all__ = [
    "HttpTargetAdapter",
    "HttpTargetConfig",
    "HttpTargetError",
    "HttpTargetHTTPError",
    "HttpTargetResponseError",
    "HttpTargetTimeoutError",
    "Target",
    "TargetRequest",
    "TargetResponse",
]
