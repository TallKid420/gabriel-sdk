"""Health namespace."""
from __future__ import annotations

from typing import TYPE_CHECKING

from gabriel_sdk.models import Health

if TYPE_CHECKING:
    from gabriel_sdk.client import AsyncGabrielClient, GabrielClient


class HealthAPI:
    def __init__(self, client: "GabrielClient") -> None:
        self._client = client

    def check(self) -> Health:
        """GET /health"""
        data = self._client._request_json("GET", "/health", authenticated=False)
        return Health(**data)

    def ready(self) -> Health:
        data = self._client._request_json("GET", "/health/ready", authenticated=False)
        return Health(**data)

    def live(self) -> Health:
        data = self._client._request_json("GET", "/health/live", authenticated=False)
        return Health(**data)


class AsyncHealthAPI:
    def __init__(self, client: "AsyncGabrielClient") -> None:
        self._client = client

    async def check(self) -> Health:
        data = await self._client._request_json("GET", "/health", authenticated=False)
        return Health(**data)

    async def ready(self) -> Health:
        data = await self._client._request_json("GET", "/health/ready", authenticated=False)
        return Health(**data)

    async def live(self) -> Health:
        data = await self._client._request_json("GET", "/health/live", authenticated=False)
        return Health(**data)
