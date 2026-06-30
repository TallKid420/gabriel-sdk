"""Resources namespace — generic Universal Resource Model CRUD."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from gabriel_sdk.models import DeleteResult, Resource, ResourceList

if TYPE_CHECKING:
    from gabriel_sdk.client import AsyncGabrielClient, GabrielClient


def _create_body(
    resource_type: str,
    attributes: dict[str, Any] | None,
    resource_id: str | None,
    version: int,
) -> dict[str, Any]:
    return {
        "resource_type": resource_type,
        "resource_id": resource_id,
        "version": version,
        "attributes": attributes or {},
    }


def _list_params(resource_type: str | None, include_deleted: bool) -> dict[str, Any]:
    params: dict[str, Any] = {"include_deleted": include_deleted}
    if resource_type is not None:
        params["resource_type"] = resource_type
    return params


class ResourcesAPI:
    def __init__(self, client: "GabrielClient") -> None:
        self._client = client

    def create(
        self,
        resource_type: str,
        *,
        attributes: dict[str, Any] | None = None,
        resource_id: str | None = None,
        version: int = 1,
        correlation_id: str | None = None,
    ) -> Resource:
        """POST /resources — mint a new resource (Core assigns its GRN)."""
        data = self._client._request_json(
            "POST",
            "/resources",
            json=_create_body(resource_type, attributes, resource_id, version),
            correlation_id=correlation_id,
        )
        return Resource(**data)

    def get(self, grn: str) -> Resource:
        """GET /resources/{grn}"""
        data = self._client._request_json("GET", f"/resources/{grn}")
        return Resource(**data)

    def list(
        self,
        *,
        resource_type: str | None = None,
        include_deleted: bool = False,
    ) -> ResourceList:
        """GET /resources"""
        data = self._client._request_json(
            "GET", "/resources", params=_list_params(resource_type, include_deleted)
        )
        return ResourceList(**data)

    def update(
        self,
        grn: str,
        *,
        attributes: dict[str, Any],
        correlation_id: str | None = None,
    ) -> Resource:
        """PATCH /resources/{grn}"""
        data = self._client._request_json(
            "PATCH",
            f"/resources/{grn}",
            json={"attributes": attributes},
            correlation_id=correlation_id,
        )
        return Resource(**data)

    def delete(self, grn: str, *, correlation_id: str | None = None) -> DeleteResult:
        """DELETE /resources/{grn}"""
        data = self._client._request_json(
            "DELETE", f"/resources/{grn}", correlation_id=correlation_id
        )
        return DeleteResult(**data)


class AsyncResourcesAPI:
    def __init__(self, client: "AsyncGabrielClient") -> None:
        self._client = client

    async def create(
        self,
        resource_type: str,
        *,
        attributes: dict[str, Any] | None = None,
        resource_id: str | None = None,
        version: int = 1,
        correlation_id: str | None = None,
    ) -> Resource:
        data = await self._client._request_json(
            "POST",
            "/resources",
            json=_create_body(resource_type, attributes, resource_id, version),
            correlation_id=correlation_id,
        )
        return Resource(**data)

    async def get(self, grn: str) -> Resource:
        data = await self._client._request_json("GET", f"/resources/{grn}")
        return Resource(**data)

    async def list(
        self,
        *,
        resource_type: str | None = None,
        include_deleted: bool = False,
    ) -> ResourceList:
        data = await self._client._request_json(
            "GET", "/resources", params=_list_params(resource_type, include_deleted)
        )
        return ResourceList(**data)

    async def update(
        self,
        grn: str,
        *,
        attributes: dict[str, Any],
        correlation_id: str | None = None,
    ) -> Resource:
        data = await self._client._request_json(
            "PATCH",
            f"/resources/{grn}",
            json={"attributes": attributes},
            correlation_id=correlation_id,
        )
        return Resource(**data)

    async def delete(self, grn: str, *, correlation_id: str | None = None) -> DeleteResult:
        data = await self._client._request_json(
            "DELETE", f"/resources/{grn}", correlation_id=correlation_id
        )
        return DeleteResult(**data)
