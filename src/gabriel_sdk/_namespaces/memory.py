"""Memory namespace — organization-scoped memory entries (MAI store)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from gabriel_sdk.models import DeleteResult, MemoryEntry

if TYPE_CHECKING:
    from gabriel_sdk.client import AsyncGabrielClient, GabrielClient


def _write_body(content: Any, metadata: dict[str, Any] | None) -> dict[str, Any]:
    return {"content": content, "metadata": metadata or {}}


class MemoryAPI:
    def __init__(self, client: "GabrielClient") -> None:
        self._client = client

    def list(self) -> list[MemoryEntry]:
        """GET /memory — list memory entries for the caller's organization."""
        data = self._client._request_json("GET", "/memory")
        return [MemoryEntry(**item) for item in data.get("items", [])]

    def write(
        self,
        content: Any,
        *,
        metadata: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> MemoryEntry:
        """POST /memory — store a new memory entry."""
        data = self._client._request_json(
            "POST", "/memory", json=_write_body(content, metadata),
            correlation_id=correlation_id,
        )
        return MemoryEntry(**data)

    def delete(self, memory_id: str, *, correlation_id: str | None = None) -> DeleteResult:
        """DELETE /memory/{memory_id}"""
        data = self._client._request_json(
            "DELETE", f"/memory/{memory_id}", correlation_id=correlation_id
        )
        return DeleteResult(**data)


class AsyncMemoryAPI:
    def __init__(self, client: "AsyncGabrielClient") -> None:
        self._client = client

    async def list(self) -> list[MemoryEntry]:
        data = await self._client._request_json("GET", "/memory")
        return [MemoryEntry(**item) for item in data.get("items", [])]

    async def write(
        self,
        content: Any,
        *,
        metadata: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> MemoryEntry:
        data = await self._client._request_json(
            "POST", "/memory", json=_write_body(content, metadata),
            correlation_id=correlation_id,
        )
        return MemoryEntry(**data)

    async def delete(
        self, memory_id: str, *, correlation_id: str | None = None
    ) -> DeleteResult:
        data = await self._client._request_json(
            "DELETE", f"/memory/{memory_id}", correlation_id=correlation_id
        )
        return DeleteResult(**data)
