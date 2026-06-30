"""Agents namespace — agents are Resources with a runtime lifecycle."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from gabriel_sdk.models import AgentState, Resource

if TYPE_CHECKING:
    from gabriel_sdk.client import AsyncGabrielClient, GabrielClient


def _create_body(name: str, runtime: str, config: dict[str, Any] | None) -> dict[str, Any]:
    return {"name": name, "runtime": runtime, "config": config or {}}


class AgentsAPI:
    def __init__(self, client: "GabrielClient") -> None:
        self._client = client

    def create(
        self,
        name: str,
        *,
        runtime: str = "mock",
        config: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Resource:
        """POST /agents"""
        data = self._client._request_json(
            "POST", "/agents", json=_create_body(name, runtime, config),
            correlation_id=correlation_id,
        )
        return Resource(**data)

    def get(self, grn: str) -> Resource:
        """GET /agents/{grn}"""
        return Resource(**self._client._request_json("GET", f"/agents/{grn}"))

    def execute(
        self,
        grn: str,
        *,
        input: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> AgentState:
        """POST /agents/{grn}/execute — requires the execute_workflow capability."""
        data = self._client._request_json(
            "POST", f"/agents/{grn}/execute", json={"input": input or {}},
            correlation_id=correlation_id,
        )
        return AgentState(**data)

    def disable(self, grn: str, *, correlation_id: str | None = None) -> AgentState:
        """POST /agents/{grn}/disable"""
        data = self._client._request_json(
            "POST", f"/agents/{grn}/disable", correlation_id=correlation_id
        )
        return AgentState(**data)

    def enable(self, grn: str, *, correlation_id: str | None = None) -> AgentState:
        """POST /agents/{grn}/enable"""
        data = self._client._request_json(
            "POST", f"/agents/{grn}/enable", correlation_id=correlation_id
        )
        return AgentState(**data)


class AsyncAgentsAPI:
    def __init__(self, client: "AsyncGabrielClient") -> None:
        self._client = client

    async def create(
        self,
        name: str,
        *,
        runtime: str = "mock",
        config: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Resource:
        data = await self._client._request_json(
            "POST", "/agents", json=_create_body(name, runtime, config),
            correlation_id=correlation_id,
        )
        return Resource(**data)

    async def get(self, grn: str) -> Resource:
        return Resource(**await self._client._request_json("GET", f"/agents/{grn}"))

    async def execute(
        self,
        grn: str,
        *,
        input: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> AgentState:
        data = await self._client._request_json(
            "POST", f"/agents/{grn}/execute", json={"input": input or {}},
            correlation_id=correlation_id,
        )
        return AgentState(**data)

    async def disable(self, grn: str, *, correlation_id: str | None = None) -> AgentState:
        data = await self._client._request_json(
            "POST", f"/agents/{grn}/disable", correlation_id=correlation_id
        )
        return AgentState(**data)

    async def enable(self, grn: str, *, correlation_id: str | None = None) -> AgentState:
        data = await self._client._request_json(
            "POST", f"/agents/{grn}/enable", correlation_id=correlation_id
        )
        return AgentState(**data)
