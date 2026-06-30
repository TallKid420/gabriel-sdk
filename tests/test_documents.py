"""Documents namespace — multipart upload marshaling."""
from __future__ import annotations


from gabriel_sdk.models import Document

from conftest import json_response

DOC = {
    "grn": "grn://acme/document/1",
    "resource_type": "document",
    "state": "active",
    "filename": "notes.txt",
    "media_type": "text/plain",
    "source_uri": "file://notes.txt",
    "content_hash": "abc123",
    "content_pointer": "store://abc123",
    "byte_size": 5,
    "event_id": "evt-1",
    "event_type": "document.ingested",
}


def test_upload_bytes_builds_multipart(make_client, recorder):
    client = make_client(lambda req: json_response(DOC, 201))
    doc = client.documents.upload(
        b"hello", filename="notes.txt", content_type="text/plain",
        source_uri="file://notes.txt",
    )
    assert isinstance(doc, Document)
    assert doc.filename == "notes.txt"
    assert doc.content_hash == "abc123"
    req = recorder.request
    assert "multipart/form-data" in req.headers["content-type"]
    body = req.content
    assert b"notes.txt" in body
    assert b"hello" in body
    assert b"file://notes.txt" in body  # source_uri form field


def test_upload_from_path(make_client, recorder, tmp_path):
    p = tmp_path / "doc.txt"
    p.write_bytes(b"filedata")
    client = make_client(lambda req: json_response(DOC, 201))
    client.documents.upload(str(p))
    body = recorder.request.content
    assert b"doc.txt" in body
    assert b"filedata" in body


def test_upload_bytes_requires_filename(make_client):
    client = make_client(lambda req: json_response(DOC, 201))
    try:
        client.documents.upload(b"hello")
    except ValueError as exc:
        assert "filename" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected ValueError")
