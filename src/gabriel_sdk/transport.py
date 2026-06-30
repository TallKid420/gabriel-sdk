"""Shared transport helpers for the sync and async clients.

This module owns the parts of the request/response lifecycle that do not
depend on whether the underlying httpx client is sync or async:

- building the per-request headers (auth + correlation id)
- turning an httpx.Response into parsed JSON or a typed exception

Keeping this here means the sync and async clients stay thin and identical in
behavior.
"""
from __future__ import annotations

import json
import uuid
from typing import Any

import httpx

from gabriel_sdk.credentials import Credentials
from gabriel_sdk.exceptions import (
    APIError,
    GabrielConnectionError,
    exception_for_status,
)


def new_correlation_id() -> str:
    """Generate a fresh correlation id (UUID4) for request tracing."""
    return str(uuid.uuid4())


def build_headers(
    credentials: Credentials,
    *,
    correlation_id: str | None,
    extra: dict[str, str] | None = None,
) -> dict[str, str]:
    """Compose the full header set for a request.

    Always propagates the principal token + capabilities and a correlation id
    (generated if not supplied) so every call is traceable end-to-end.
    """
    headers = credentials.auth_headers()
    headers["X-Correlation-ID"] = correlation_id or new_correlation_id()
    if extra:
        headers.update(extra)
    return headers


def _extract_error(response: httpx.Response) -> tuple[str, str | None, Any]:
    """Pull (detail, request_id, body) out of a Core error response."""
    detail: str
    request_id: str | None = None
    body: Any
    try:
        body = response.json()
    except Exception:
        body = response.text
        detail = body or response.reason_phrase or "Request failed"
        return detail, request_id, body

    if isinstance(body, dict):
        detail = str(body.get("detail") or body.get("message") or response.reason_phrase)
        rid = body.get("request_id")
        request_id = str(rid) if rid is not None else None
    else:
        detail = str(body)
    return detail, request_id, body


def handle_response(response: httpx.Response) -> Any:
    """Return parsed JSON for 2xx, else raise the mapped APIError.

    Returns ``None`` for empty (204 / no content) successful responses.
    """
    if response.is_success:
        if response.status_code == 204 or not response.content:
            return None
        try:
            return response.json()
        except Exception:
            return response.text

    detail, request_id, body = _extract_error(response)
    exc_type = exception_for_status(response.status_code)
    raise exc_type(
        detail,
        status_code=response.status_code,
        request_id=request_id,
        response_body=body,
    )


def wrap_transport_error(exc: httpx.HTTPError) -> APIError | GabrielConnectionError:
    """Convert a low-level httpx error into an SDK error."""
    return GabrielConnectionError(f"Failed to reach Gabriel Core: {exc}")


class SSEDecoder:
    """Incremental Server-Sent Events decoder.

    Feed it raw lines (as produced by ``httpx``'s ``iter_lines``); it buffers
    ``data:`` lines and emits the decoded JSON payload of each event once the
    terminating blank line is seen. Works identically for sync and async
    streams since it is just stateful line processing.
    """

    def __init__(self) -> None:
        self._data: list[str] = []

    def feed(self, line: str) -> Any | None:
        """Process one line; return a decoded payload when an event completes."""
        # Strip a single trailing newline; httpx iter_lines usually omits it.
        line = line.rstrip("\n").rstrip("\r")
        if line == "":
            return self._dispatch()
        if line.startswith(":"):
            return None  # comment / heartbeat
        if line.startswith("data:"):
            self._data.append(line[len("data:"):].lstrip(" "))
        # Other SSE fields (event:, id:, retry:) are ignored — Core only uses data.
        return None

    def _dispatch(self) -> Any | None:
        if not self._data:
            return None
        raw = "\n".join(self._data)
        self._data = []
        raw = raw.strip()
        if not raw:
            return None
        try:
            return json.loads(raw)
        except (ValueError, TypeError):
            return None
