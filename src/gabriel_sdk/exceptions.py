"""Exception hierarchy for the Gabriel SDK.

These mirror the Core gateway's HTTP error contract:
    {"detail": "<message>", "request_id": "<id>"}

The SDK maps HTTP status codes to typed exceptions so Application code can
handle, e.g., PEEL authorization denials (403) distinctly from missing
resources (404).
"""
from __future__ import annotations

from typing import Any


class GabrielError(Exception):
    """Base class for all SDK errors."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        request_id: str | None = None,
        response_body: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.request_id = request_id
        self.response_body = response_body

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        base = self.message
        if self.status_code is not None:
            base = f"[{self.status_code}] {base}"
        if self.request_id:
            base = f"{base} (request_id={self.request_id})"
        return base


class GabrielConnectionError(GabrielError):
    """Raised when the Core service cannot be reached (network/timeout)."""


class APIError(GabrielError):
    """Base class for errors returned by the Core API (an HTTP response)."""


class AuthenticationError(APIError):
    """HTTP 401 — missing or invalid principal token."""


class AuthorizationError(APIError):
    """HTTP 403 — authenticated but denied by PEEL (capability/tenant/policy)."""


class NotFoundError(APIError):
    """HTTP 404 — resource does not exist."""


class ConflictError(APIError):
    """HTTP 409 — conflicting state (e.g. version/optimistic concurrency)."""


class ValidationError(APIError):
    """HTTP 422 — request failed validation at the gateway."""


class ServerError(APIError):
    """HTTP 5xx — Core failed to process the request."""


_STATUS_EXCEPTIONS: dict[int, type[APIError]] = {
    401: AuthenticationError,
    403: AuthorizationError,
    404: NotFoundError,
    409: ConflictError,
    422: ValidationError,
}


def exception_for_status(status_code: int) -> type[APIError]:
    """Return the most specific APIError subclass for an HTTP status code."""
    if status_code in _STATUS_EXCEPTIONS:
        return _STATUS_EXCEPTIONS[status_code]
    if status_code >= 500:
        return ServerError
    return APIError
