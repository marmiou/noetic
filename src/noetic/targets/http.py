"""Configurable HTTP adapter for AI-powered target applications."""

from __future__ import annotations

import http.client
import json
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import cast
from urllib.parse import urlsplit, urlunsplit

from noetic.targets.models import TargetRequest, TargetResponse


class HttpTargetError(RuntimeError):
    """Base error raised when an HTTP target cannot complete a request."""


class HttpTargetTimeoutError(HttpTargetError):
    """Raised when an HTTP target connection or response times out."""


class HttpTargetHTTPError(HttpTargetError):
    """Raised when an HTTP target returns a non-success status."""


class HttpTargetResponseError(HttpTargetError):
    """Raised when an HTTP target response cannot be interpreted."""


def _empty_string_mapping() -> dict[str, str]:
    return {}


def _default_request_mapping() -> dict[str, str]:
    return {"prompt": "input"}


def _freeze_string_mapping(name: str, value: object) -> Mapping[str, str]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{name} must be a mapping")
    entries = cast(Mapping[object, object], value)
    copied: dict[str, str] = {}
    for key, item in entries.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError(f"{name} keys must be non-empty strings")
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{name} values must be non-empty strings")
        copied[key] = item
    return MappingProxyType(copied)


@dataclass(frozen=True, slots=True)
class HttpTargetConfig:
    """Configuration for an HTTP target.

    request_mapping maps JSON body keys to TargetRequest attributes. Supported
    attributes are input, target_id, and correlation_id. env_headers maps HTTP
    header names to environment variable names; secret values are resolved at
    send time and are never stored in this configuration.
    """

    base_url: str
    endpoint: str
    request_mapping: Mapping[str, str] = field(default_factory=_default_request_mapping)
    response_path: str = "output"
    headers: Mapping[str, str] = field(default_factory=_empty_string_mapping, repr=False)
    env_headers: Mapping[str, str] = field(default_factory=_empty_string_mapping, repr=False)
    connect_timeout: float = 5.0
    read_timeout: float = 30.0

    def __post_init__(self) -> None:
        parsed = urlsplit(self.base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("base_url must be an absolute HTTP or HTTPS URL")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("base_url must not contain credentials")
        if parsed.query or parsed.fragment:
            raise ValueError("base_url must not contain a query or fragment")
        if not self.endpoint.strip():
            raise ValueError("endpoint must be a non-empty path")
        endpoint = urlsplit(self.endpoint)
        if endpoint.scheme or endpoint.netloc or endpoint.query or endpoint.fragment:
            raise ValueError("endpoint must be a path without a host, query, or fragment")
        if not self.response_path.strip():
            raise ValueError("response_path must be a non-empty dotted path")
        if self.connect_timeout <= 0 or self.read_timeout <= 0:
            raise ValueError("connection and read timeouts must be greater than zero")

        request_mapping = _freeze_string_mapping("request_mapping", self.request_mapping)
        supported_fields = {"input", "target_id", "correlation_id"}
        unsupported = set(request_mapping.values()) - supported_fields
        if unsupported:
            raise ValueError("request_mapping values must be input, target_id, or correlation_id")

        object.__setattr__(self, "request_mapping", request_mapping)
        object.__setattr__(self, "headers", _freeze_string_mapping("headers", self.headers))
        object.__setattr__(
            self, "env_headers", _freeze_string_mapping("env_headers", self.env_headers)
        )


class HttpTargetAdapter:
    """Send Noetic target requests to an HTTP JSON endpoint using POST."""

    def __init__(self, config: HttpTargetConfig) -> None:
        self._config = config

    def send(self, request: TargetRequest) -> TargetResponse:
        """Send a JSON request and extract a string response from JSON."""
        parsed = urlsplit(self._config.base_url)
        scheme = parsed.scheme
        host = parsed.hostname
        if host is None:  # Config validation makes this unreachable.
            raise HttpTargetError("HTTP target has an invalid host")
        port = parsed.port
        base_path = parsed.path.rstrip("/")
        endpoint = self._config.endpoint.lstrip("/")
        path = f"{base_path}/{endpoint}" if base_path else f"/{endpoint}"
        if not path.startswith("/"):
            path = f"/{path}"
        if parsed.query:
            path = urlunsplit(("", "", path, parsed.query, ""))

        payload = {
            json_key: getattr(request, request_field)
            for json_key, request_field in self._config.request_mapping.items()
        }
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            **self._config.headers,
        }
        for header_name, env_name in self._config.env_headers.items():
            value = os.environ.get(env_name)
            if value is None:
                raise ValueError(f"Required environment variable {env_name!r} is not set")
            headers[header_name] = value

        connection_type = (
            http.client.HTTPSConnection if scheme == "https" else http.client.HTTPConnection
        )
        connection = connection_type(host, port=port, timeout=self._config.connect_timeout)
        try:
            connection.connect()
            if connection.sock is None:
                raise HttpTargetError("HTTP target connection was not established")
            connection.sock.settimeout(self._config.read_timeout)
            connection.request("POST", path, json.dumps(payload), headers)
            response = connection.getresponse()
            body = response.read()
        except TimeoutError:
            raise HttpTargetTimeoutError("HTTP target request timed out") from None
        except (OSError, http.client.HTTPException):
            raise HttpTargetError("HTTP target request failed due to a network error") from None
        finally:
            connection.close()

        if not 200 <= response.status < 300:
            raise HttpTargetHTTPError(f"HTTP target returned status {response.status}")

        try:
            document = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise HttpTargetResponseError("HTTP target response must contain valid JSON") from error

        value: object = document
        for segment in self._config.response_path.split("."):
            if isinstance(value, dict):
                response_object = cast(dict[str, object], value)
                if segment in response_object:
                    value = response_object[segment]
                    continue
            if isinstance(value, list):
                response_array = cast(list[object], value)
                if segment.isdigit() and int(segment) < len(response_array):
                    value = response_array[int(segment)]
                    continue
            else:
                raise HttpTargetResponseError(
                    f"HTTP target response is missing configured path "
                    f"{self._config.response_path!r}"
                )

        if not isinstance(value, str) or not value.strip():
            raise HttpTargetResponseError("HTTP target response value must be a non-empty string")

        return TargetResponse(
            target_id=request.target_id,
            correlation_id=request.correlation_id,
            output=value,
            metadata={"http_status": str(response.status)},
        )
