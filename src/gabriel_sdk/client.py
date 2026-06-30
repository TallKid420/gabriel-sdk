"""The Gabriel SDK clients.

``GabrielClient`` (sync) and ``AsyncGabrielClient`` (async) are thin wrappers
over an ``httpx`` client. They own:

- connection lifecycle (base_url, timeout, headers, close)
- the single request primitive ``_request_json`` used by every namespace
- the SSE streaming primitive used by the events namespace

All business logic lives in Core; the clients only marshal requests and map
responses to typed models/exceptions.
"""
from __future__ import annotations

from typing import Any, AsyncIterator, Iterator

import httpx

from gabriel_sdk.credentials import Credentials
from gabriel_sdk.transport import (
    SSEDecoder,
    build_headers,
    handle_response,
    wrap_transport_error,
)
from gabriel_sdk._namespaces.agents import AgentsAPI, AsyncAgentsAPI
from gabriel_sdk._namespaces.documents import AsyncDocumentsAPI, DocumentsAPI
from gabriel_sdk._namespaces.events import AsyncEventsAPI, EventsAPI
from gabriel_sdk._namespaces.health import AsyncHealthAPI, HealthAPI
from gabriel_sdk._namespaces.memory import AsyncMemoryAPI, MemoryAPI
from gabriel_sdk._namespaces.resources import AsyncResourcesAPI, ResourcesAPI

DEFAULT_TIMEOUT = 30.0
_USER_AGENT = "gabriel-sdk/0.1"


def _prepare_headers(
    credentials: Credentials,
    *,
    authenticated: bool,
    correlation_id: str | None,
) -> dict[str, str]:
    """Build request headers, honoring whether the route needs auth."""
    if authenticated:
        headers = build_headers(credentials, correlation_id=correlation_id)
    else:
        # Public route (health/docs): still send a correlation id for tracing.
        from gabriel_sdk.transport import new_correlation_id

        headers = {"X-Correlation-ID": correlation_id or new_correlation_id()}
    headers["User-Agent"] = _USER_AGENT
    headers.setdefault("Accept", "application/json")
    return headers


class GabrielClient:
    """Synchronous client for the Gabriel Core gateway.

    Example::

        creds = Credentials.for_principal(
            org="acme", principal_type="user", principal_id="alice",
            capabilities=["read_resource"],
        )
        with GabrielClient("http://localhost:8000", creds) as gabriel:
            print(gabriel.health.check().status)
            resources = gabriel.resources.list()
    """

    def __init__(
        self,
        base_url: str,
        credentials: Credentials,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        transport: httpx.BaseTransport | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.credentials = credentials
        self._base_url = base_url.rstrip("/")
        if http_client is not None:
            self._http = http_client
            self._owns_http = False
        else:
            self._http = httpx.Client(
                base_url=self._base_url, timeout=timeout, transport=transport
            )
            self._owns_http = True

        # Namespaces.
        self.health = HealthAPI(self)
        self.resources = ResourcesAPI(self)
        self.agents = AgentsAPI(self)
        self.documents = DocumentsAPI(self)
        self.memory = MemoryAPI(self)
        self.events = EventsAPI(self)

    # -- request primitives ------------------------------------------------
    def _request_json(
        self,
        method: str,
        path: str,
        *,
        json: Any | None = None,
        params: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        correlation_id: str | None = None,
        authenticated: bool = True,
    ) -> Any:
        headers = _prepare_headers(
            self.credentials, authenticated=authenticated, correlation_id=correlation_id
        )
        try:
            response = self._http.request(
                method, path, json=json, params=params, files=files,
                data=data, headers=headers,
            )
        except httpx.HTTPError as exc:
            raise wrap_transport_error(exc) from exc
        return handle_response(response)

    def _stream_sse(
        self, path: str, *, params: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Iterator[Any]:
        headers = _prepare_headers(
            self.credentials, authenticated=True, correlation_id=correlation_id
        )
        headers["Accept"] = "text/event-stream"
        decoder = SSEDecoder()
        try:
            with self._http.stream("GET", path, params=params, headers=headers) as response:
                if not response.is_success:
                    response.read()
                    handle_response(response)  # raises mapped error
                for line in response.iter_lines():
                    payload = decoder.feed(line)
                    if payload is not None:
                        yield payload
        except httpx.HTTPError as exc:
            raise wrap_transport_error(exc) from exc

    # -- lifecycle ---------------------------------------------------------
    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> "GabrielClient":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()


class AsyncGabrielClient:
    """Asynchronous client for the Gabriel Core gateway.

    Example::

        async with AsyncGabrielClient("http://localhost:8000", creds) as gabriel:
            await gabriel.resources.create("note", attributes={"body": "hi"})
            async for event in gabriel.events.stream():
                print(event.type)
    """

    def __init__(
        self,
        base_url: str,
        credentials: Credentials,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        transport: httpx.AsyncBaseTransport | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.credentials = credentials
        self._base_url = base_url.rstrip("/")
        if http_client is not None:
            self._http = http_client
            self._owns_http = False
        else:
            self._http = httpx.AsyncClient(
                base_url=self._base_url, timeout=timeout, transport=transport
            )
            self._owns_http = True

        self.health = AsyncHealthAPI(self)
        self.resources = AsyncResourcesAPI(self)
        self.agents = AsyncAgentsAPI(self)
        self.documents = AsyncDocumentsAPI(self)
        self.memory = AsyncMemoryAPI(self)
        self.events = AsyncEventsAPI(self)

    async def _request_json(
        self,
        method: str,
        path: str,
        *,
        json: Any | None = None,
        params: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        correlation_id: str | None = None,
        authenticated: bool = True,
    ) -> Any:
        headers = _prepare_headers(
            self.credentials, authenticated=authenticated, correlation_id=correlation_id
        )
        try:
            response = await self._http.request(
                method, path, json=json, params=params, files=files,
                data=data, headers=headers,
            )
        except httpx.HTTPError as exc:
            raise wrap_transport_error(exc) from exc
        return handle_response(response)

    async def _astream_sse(
        self, path: str, *, params: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> AsyncIterator[Any]:
        headers = _prepare_headers(
            self.credentials, authenticated=True, correlation_id=correlation_id
        )
        headers["Accept"] = "text/event-stream"
        decoder = SSEDecoder()
        try:
            async with self._http.stream(
                "GET", path, params=params, headers=headers
            ) as response:
                if not response.is_success:
                    await response.aread()
                    handle_response(response)
                async for line in response.aiter_lines():
                    payload = decoder.feed(line)
                    if payload is not None:
                        yield payload
        except httpx.HTTPError as exc:
            raise wrap_transport_error(exc) from exc

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> "AsyncGabrielClient":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()
