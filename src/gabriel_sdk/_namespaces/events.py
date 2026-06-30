"""Events namespace — read the org-scoped event log and stream live events."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, AsyncIterator, Iterator

from gabriel_sdk.models import Event, EventList

if TYPE_CHECKING:
    from gabriel_sdk.client import AsyncGabrielClient, GabrielClient


def _list_params(event_type: str | None, limit: int | None) -> dict[str, Any]:
    params: dict[str, Any] = {}
    if event_type is not None:
        params["event_type"] = event_type
    if limit is not None:
        params["limit"] = limit
    return params


class EventsAPI:
    def __init__(self, client: "GabrielClient") -> None:
        self._client = client

    def list(
        self,
        *,
        event_type: str | None = None,
        limit: int | None = None,
    ) -> EventList:
        """GET /events — list recorded events for the caller's organization."""
        data = self._client._request_json(
            "GET", "/events", params=_list_params(event_type, limit)
        )
        return EventList(**data)

    def get(self, event_id: str) -> Event:
        """GET /events/{event_id}"""
        return Event(**self._client._request_json("GET", f"/events/{event_id}"))

    def stream(self, *, correlation_id: str | None = None) -> Iterator[Event]:
        """GET /events/stream — yield events as they occur (Server-Sent Events).

        Blocks while iterating; break out of the loop to close the connection.
        """
        for payload in self._client._stream_sse("/events/stream", correlation_id=correlation_id):
            yield Event(**payload)


class AsyncEventsAPI:
    def __init__(self, client: "AsyncGabrielClient") -> None:
        self._client = client

    async def list(
        self,
        *,
        event_type: str | None = None,
        limit: int | None = None,
    ) -> EventList:
        data = await self._client._request_json(
            "GET", "/events", params=_list_params(event_type, limit)
        )
        return EventList(**data)

    async def get(self, event_id: str) -> Event:
        return Event(**await self._client._request_json("GET", f"/events/{event_id}"))

    async def stream(self, *, correlation_id: str | None = None) -> AsyncIterator[Event]:
        """GET /events/stream — async-iterate events as they occur (SSE)."""
        async for payload in self._client._astream_sse(
            "/events/stream", correlation_id=correlation_id
        ):
            yield Event(**payload)
