"""Shared test fixtures.

All tests run against an in-process ``httpx.MockTransport`` so the suite never
touches the network. A small ``record`` helper captures the last request so
tests can assert on header propagation (auth, capabilities, correlation id).
"""
from __future__ import annotations

from typing import Any, Callable

import httpx
import pytest

from gabriel_sdk import AsyncGabrielClient, Credentials, GabrielClient

BASE_URL = "http://core.test"


@pytest.fixture
def credentials() -> Credentials:
    return Credentials.for_principal(
        org="acme",
        principal_type="user",
        principal_id="alice",
        capabilities=["read_resource", "write_resource", "execute_workflow"],
        principal_name="Alice",
    )


class Recorder:
    """Captures the most recent request seen by the mock transport."""

    def __init__(self) -> None:
        self.request: httpx.Request | None = None

    @property
    def headers(self) -> httpx.Headers:
        assert self.request is not None, "no request recorded"
        return self.request.headers


def make_handler(
    recorder: Recorder,
    responder: Callable[[httpx.Request], httpx.Response],
) -> Callable[[httpx.Request], httpx.Response]:
    def handler(request: httpx.Request) -> httpx.Response:
        recorder.request = request
        return responder(request)

    return handler


@pytest.fixture
def recorder() -> Recorder:
    return Recorder()


@pytest.fixture
def make_client(credentials: Credentials, recorder: Recorder):
    """Factory: build a sync client wired to a mock responder."""

    def _factory(responder: Callable[[httpx.Request], httpx.Response]) -> GabrielClient:
        transport = httpx.MockTransport(make_handler(recorder, responder))
        return GabrielClient(BASE_URL, credentials, transport=transport)

    return _factory


@pytest.fixture
def make_async_client(credentials: Credentials, recorder: Recorder):
    """Factory: build an async client wired to a mock responder."""

    def _factory(
        responder: Callable[[httpx.Request], httpx.Response]
    ) -> AsyncGabrielClient:
        transport = httpx.MockTransport(make_handler(recorder, responder))
        return AsyncGabrielClient(BASE_URL, credentials, transport=transport)

    return _factory


def json_response(payload: Any, status_code: int = 200) -> httpx.Response:
    return httpx.Response(status_code, json=payload)
