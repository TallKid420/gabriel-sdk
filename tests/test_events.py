"""Events namespace — listing, fetching, and SSE streaming."""
from __future__ import annotations

import httpx

from gabriel_sdk.models import Event, EventList

from conftest import json_response

EVENT = {
    "id": "evt-1",
    "type": "resource.created",
    "principal_id": "principal://acme/user/alice",
    "organization_id": "acme",
    "resource_grn": "grn://acme/note/1",
    "occurred_at": "2025-01-01T00:00:00Z",
    "payload": {"k": "v"},
    "metadata": {},
}


def test_list_events(make_client, recorder):
    client = make_client(lambda req: json_response({"items": [EVENT]}))
    result = client.events.list(event_type="resource.created", limit=10)
    assert isinstance(result, EventList)
    assert result.items[0].type == "resource.created"
    assert recorder.request.url.params["event_type"] == "resource.created"
    assert recorder.request.url.params["limit"] == "10"


def test_get_event(make_client):
    client = make_client(lambda req: json_response(EVENT))
    event = client.events.get("evt-1")
    assert isinstance(event, Event)
    assert event.id == "evt-1"


def _sse_body(*events: dict) -> bytes:
    import json as _json

    chunks = [f"data: {_json.dumps(e)}\n\n" for e in events]
    return "".join(chunks).encode()


def test_stream_yields_events(make_client, recorder):
    body = _sse_body(EVENT, {**EVENT, "id": "evt-2"})
    client = make_client(
        lambda req: httpx.Response(
            200, content=body, headers={"content-type": "text/event-stream"}
        )
    )
    received = list(client.events.stream())
    assert [e.id for e in received] == ["evt-1", "evt-2"]
    assert recorder.headers["Accept"] == "text/event-stream"


def test_stream_propagates_auth(make_client, recorder):
    client = make_client(
        lambda req: httpx.Response(200, content=_sse_body(EVENT))
    )
    list(client.events.stream())
    assert recorder.headers["Authorization"] == "Bearer principal://acme/user/alice"
