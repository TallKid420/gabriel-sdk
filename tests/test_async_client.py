"""Async client parity — requests, error mapping, and async SSE streaming."""
from __future__ import annotations

import json

import httpx
import pytest

from gabriel_sdk import AuthorizationError
from gabriel_sdk.models import AgentState, Event, Resource

from conftest import json_response

RESOURCE = {
    "grn": "grn://acme/note/1",
    "resource_type": "note",
    "state": "active",
    "attributes": {},
}
EVENT = {
    "id": "evt-1",
    "type": "resource.created",
    "principal_id": "principal://acme/user/alice",
    "organization_id": "acme",
    "payload": {},
    "metadata": {},
}


async def test_async_create(make_async_client, recorder):
    client = make_async_client(lambda req: json_response(RESOURCE, 201))
    result = await client.resources.create("note", attributes={"a": 1})
    assert isinstance(result, Resource)
    assert recorder.headers["Authorization"] == "Bearer principal://acme/user/alice"
    await client.aclose()


async def test_async_execute(make_async_client):
    client = make_async_client(
        lambda req: json_response(
            {"grn": "grn://acme/agent/1", "status": "ok", "last_event": "e"}
        )
    )
    state = await client.agents.execute("grn://acme/agent/1", input={"x": 1})
    assert isinstance(state, AgentState)
    await client.aclose()


async def test_async_error_mapping(make_async_client):
    client = make_async_client(
        lambda req: httpx.Response(403, json={"detail": "denied"})
    )
    with pytest.raises(AuthorizationError):
        await client.resources.list()
    await client.aclose()


async def test_async_context_manager(make_async_client):
    client = make_async_client(lambda req: json_response({"status": "ok"}))
    async with client as c:
        health = await c.health.check()
        assert health.status == "ok"


async def test_async_stream(make_async_client):
    body = (
        f"data: {json.dumps(EVENT)}\n\n"
        f"data: {json.dumps({**EVENT, 'id': 'evt-2'})}\n\n"
    ).encode()
    client = make_async_client(
        lambda req: httpx.Response(
            200, content=body, headers={"content-type": "text/event-stream"}
        )
    )
    received = []
    async for event in client.events.stream():
        assert isinstance(event, Event)
        received.append(event.id)
    assert received == ["evt-1", "evt-2"]
    await client.aclose()
