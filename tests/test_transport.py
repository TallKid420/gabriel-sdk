"""Error mapping, header propagation, and SSE decoding."""
from __future__ import annotations

import httpx
import pytest

from gabriel_sdk import (
    APIError,
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    GabrielConnectionError,
    NotFoundError,
    ServerError,
    ValidationError,
)
from gabriel_sdk.transport import SSEDecoder

from conftest import json_response


@pytest.mark.parametrize(
    "status,exc",
    [
        (401, AuthenticationError),
        (403, AuthorizationError),
        (404, NotFoundError),
        (409, ConflictError),
        (422, ValidationError),
        (500, ServerError),
        (418, APIError),
    ],
)
def test_status_maps_to_exception(make_client, status, exc):
    client = make_client(
        lambda req: httpx.Response(
            status, json={"detail": "boom", "request_id": "req-1"}
        )
    )
    with pytest.raises(exc) as info:
        client.resources.list()
    err = info.value
    assert err.status_code == status
    assert err.request_id == "req-1"
    assert "boom" in err.message


def test_connection_error_wrapped(make_client):
    def boom(req):
        raise httpx.ConnectError("refused")

    client = make_client(boom)
    with pytest.raises(GabrielConnectionError):
        client.resources.list()


def test_headers_propagated(make_client, recorder):
    client = make_client(lambda req: json_response({"items": []}))
    client.resources.list()
    headers = recorder.headers
    assert headers["Authorization"] == "Bearer principal://acme/user/alice"
    assert "read_resource" in headers["X-Capabilities"]
    assert headers["X-Principal-Name"] == "Alice"
    assert headers["X-Correlation-ID"]  # auto-generated


def test_explicit_correlation_id_used(make_client, recorder):
    client = make_client(lambda req: json_response({"deleted": True, "grn": "g"}))
    client.resources.delete("grn://acme/x", correlation_id="trace-123")
    assert recorder.headers["X-Correlation-ID"] == "trace-123"


def test_health_is_unauthenticated(make_client, recorder):
    client = make_client(lambda req: json_response({"status": "ok"}))
    client.health.check()
    assert "Authorization" not in recorder.headers
    assert recorder.headers["X-Correlation-ID"]


def test_sse_decoder_emits_on_blank_line():
    decoder = SSEDecoder()
    assert decoder.feed('data: {"type": "a"}') is None
    payload = decoder.feed("")
    assert payload == {"type": "a"}


def test_sse_decoder_ignores_comments_and_bad_json():
    decoder = SSEDecoder()
    assert decoder.feed(": heartbeat") is None
    assert decoder.feed("data: not-json") is None
    assert decoder.feed("") is None  # bad json silently dropped
