"""Resources namespace CRUD."""
from __future__ import annotations

import json


from gabriel_sdk.models import DeleteResult, Resource, ResourceList

from conftest import json_response

RESOURCE = {
    "grn": "grn://acme/note/1",
    "resource_type": "note",
    "state": "active",
    "attributes": {"body": "hello"},
}


def test_create_sends_body_and_parses(make_client, recorder):
    client = make_client(lambda req: json_response(RESOURCE, 201))
    result = client.resources.create("note", attributes={"body": "hello"})
    assert isinstance(result, Resource)
    assert result.grn == "grn://acme/note/1"
    body = json.loads(recorder.request.content)
    assert body["resource_type"] == "note"
    assert body["version"] == 1
    assert body["attributes"] == {"body": "hello"}


def test_list_passes_filters(make_client, recorder):
    client = make_client(lambda req: json_response({"items": [RESOURCE]}))
    result = client.resources.list(resource_type="note", include_deleted=True)
    assert isinstance(result, ResourceList)
    assert result.items[0].grn == "grn://acme/note/1"
    assert recorder.request.url.params["resource_type"] == "note"
    assert recorder.request.url.params["include_deleted"] == "true"


def test_get_uses_grn_path(make_client, recorder):
    client = make_client(lambda req: json_response(RESOURCE))
    client.resources.get("grn://acme/note/1")
    assert recorder.request.method == "GET"
    assert "grn://acme/note/1" in str(recorder.request.url)


def test_update_sends_patch(make_client, recorder):
    client = make_client(lambda req: json_response(RESOURCE))
    client.resources.update("grn://acme/note/1", attributes={"body": "x"})
    assert recorder.request.method == "PATCH"
    assert json.loads(recorder.request.content) == {"attributes": {"body": "x"}}


def test_delete_returns_result(make_client):
    client = make_client(
        lambda req: json_response({"deleted": True, "grn": "grn://acme/note/1"})
    )
    result = client.resources.delete("grn://acme/note/1")
    assert isinstance(result, DeleteResult)
    assert result.deleted is True
