"""Memory namespace."""
from __future__ import annotations

import json

from gabriel_sdk.models import DeleteResult, MemoryEntry

from conftest import json_response

ENTRY = {"id": "m1", "organization_id": "acme", "content": "remember", "metadata": {}}


def test_list_returns_entries(make_client):
    client = make_client(lambda req: json_response({"items": [ENTRY]}))
    entries = client.memory.list()
    assert len(entries) == 1
    assert isinstance(entries[0], MemoryEntry)
    assert entries[0].id == "m1"


def test_write_posts_content(make_client, recorder):
    client = make_client(lambda req: json_response(ENTRY, 201))
    entry = client.memory.write("remember", metadata={"tag": "x"})
    assert isinstance(entry, MemoryEntry)
    body = json.loads(recorder.request.content)
    assert body == {"content": "remember", "metadata": {"tag": "x"}}


def test_delete_returns_result(make_client, recorder):
    client = make_client(lambda req: json_response({"deleted": True, "id": "m1"}))
    result = client.memory.delete("m1")
    assert isinstance(result, DeleteResult)
    assert result.deleted is True
    assert recorder.request.method == "DELETE"
    assert str(recorder.request.url).endswith("/memory/m1")
