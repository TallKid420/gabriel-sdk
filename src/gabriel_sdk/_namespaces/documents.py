"""Documents namespace — upload binary content for ingestion by Core.

The SDK only marshals bytes to the Core gateway; all normalization, hashing
and content storage happen inside Core. This keeps the SDK thin.
"""
from __future__ import annotations

import os
from typing import TYPE_CHECKING, Any, BinaryIO

from gabriel_sdk.models import Document, Resource

if TYPE_CHECKING:
    from gabriel_sdk.client import AsyncGabrielClient, GabrielClient

# A source of file content: a path, raw bytes, or an open binary file object.
FileSource = "str | bytes | os.PathLike[str] | BinaryIO"


def _resolve_content(
    source: "str | bytes | os.PathLike[str] | BinaryIO",
    filename: str | None,
) -> tuple[str, bytes]:
    """Normalize a file source into ``(filename, content_bytes)``.

    Accepts a filesystem path, raw bytes, or an open binary file handle.
    """
    if isinstance(source, bytes):
        if not filename:
            raise ValueError("filename is required when uploading raw bytes")
        return filename, source

    if isinstance(source, (str, os.PathLike)):
        path = os.fspath(source)
        with open(path, "rb") as fh:
            content = fh.read()
        return filename or os.path.basename(path), content

    # Assume a binary file-like object.
    content = source.read()
    if isinstance(content, str):  # text-mode handle — re-encode defensively.
        content = content.encode("utf-8")
    name = filename or getattr(source, "name", None)
    if not name:
        raise ValueError("filename could not be inferred; pass filename=")
    return os.path.basename(str(name)), content


def _build_multipart(
    source: "str | bytes | os.PathLike[str] | BinaryIO",
    filename: str | None,
    content_type: str | None,
    source_uri: str | None,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Return ``(files, data)`` kwargs for the multipart upload request."""
    name, content = _resolve_content(source, filename)
    files = {"file": (name, content, content_type or "application/octet-stream")}
    data: dict[str, str] = {}
    if source_uri is not None:
        data["source_uri"] = source_uri
    return files, data


class DocumentsAPI:
    def __init__(self, client: "GabrielClient") -> None:
        self._client = client

    def upload(
        self,
        source: "str | bytes | os.PathLike[str] | BinaryIO",
        *,
        filename: str | None = None,
        content_type: str | None = None,
        source_uri: str | None = None,
        correlation_id: str | None = None,
    ) -> Document:
        """POST /documents — upload file content for ingestion.

        ``source`` may be a path, raw bytes, or an open binary file object.
        Requires the ``ingest_document`` capability on the principal.
        """
        files, data = _build_multipart(source, filename, content_type, source_uri)
        result = self._client._request_json(
            "POST", "/documents", files=files, data=data, correlation_id=correlation_id
        )
        return Document(**result)

    def get(self, grn: str) -> Resource:
        """GET /documents/{grn} — fetch the document resource projection."""
        return Resource(**self._client._request_json("GET", f"/documents/{grn}"))


class AsyncDocumentsAPI:
    def __init__(self, client: "AsyncGabrielClient") -> None:
        self._client = client

    async def upload(
        self,
        source: "str | bytes | os.PathLike[str] | BinaryIO",
        *,
        filename: str | None = None,
        content_type: str | None = None,
        source_uri: str | None = None,
        correlation_id: str | None = None,
    ) -> Document:
        files, data = _build_multipart(source, filename, content_type, source_uri)
        result = await self._client._request_json(
            "POST", "/documents", files=files, data=data, correlation_id=correlation_id
        )
        return Document(**result)

    async def get(self, grn: str) -> Resource:
        return Resource(**await self._client._request_json("GET", f"/documents/{grn}"))
