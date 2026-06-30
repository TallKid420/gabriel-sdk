"""Agents namespace."""
from __future__ import annotations

import json

from gabriel_sdk.models import AgentState, Resource

from conftest import json_response

AGENT = {
    "grn": "grn://acme/agent/1",
    "resource_type": "agent",
    "state": "active",
    "attributes": {"name": "helper"},
}


def test_create_sends_runtime_and_config(make_client, recorder):
    client = make_client(lambda req: json_response(AGENT, 201))
    result = client.agents.create("helper", config={"model": "mock"})
    assert isinstance(result, Resource)
    body = json.loads(recorder.request.content)
    assert body == {"name": "helper", "runtime": "mock", "config": {"model": "mock"}}


def test_execute_returns_agent_state(make_client, recorder):
    client = make_client(
        lambda req: json_response(
            {"grn": "grn://acme/agent/1", "status": "completed", "last_event": "evt-9"}
        )
    )
    state = client.agents.execute("grn://acme/agent/1", input={"prompt": "hi"})
    assert isinstance(state, AgentState)
    assert state.status == "completed"
    assert state.last_event == "evt-9"
    assert "/execute" in str(recorder.request.url)
    assert json.loads(recorder.request.content) == {"input": {"prompt": "hi"}}


def test_disable_enable(make_client, recorder):
    payload = {"grn": "grn://acme/agent/1", "status": "disabled", "last_event": "e"}
    client = make_client(lambda req: json_response(payload))
    client.agents.disable("grn://acme/agent/1")
    assert str(recorder.request.url).endswith("/disable")
    client.agents.enable("grn://acme/agent/1")
    assert str(recorder.request.url).endswith("/enable")
