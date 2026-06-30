# gabriel-sdk

The thin, typed Python client for the **Gabriel Core** platform.

The SDK is a **transport layer only**. It authenticates with a principal
token, propagates the principal's capabilities and a correlation id on every
request, and maps Core's HTTP responses to typed models and exceptions. It
contains **no business, chat, or LLM logic** — that belongs to the Application
(Desktop) layer. This keeps the platform's three-layer boundary intact:

```
Application (Desktop)  ──uses──▶  gabriel-sdk  ──HTTP──▶  Gabriel Core
   chat / agents / UI              (this repo)            identity · PEEL · URM
```

## Install

```bash
pip install gabriel-sdk
# or, from a checkout:
pip install -e ".[dev]"
```

Requires Python 3.10+.

## Authentication

Every call carries a **principal token** and the principal's **capabilities**.
Core authenticates the token and PEEL authorizes the action against those
capabilities and the tenant boundary.

```python
from gabriel_sdk import Credentials

creds = Credentials.for_principal(
    org="acme",
    principal_type="user",
    principal_id="alice",
    capabilities=["read_resource", "write_resource", "execute_workflow"],
    principal_name="Alice",  # optional, for traceability
)
```

This produces the headers Core expects:

| Header | Value |
| --- | --- |
| `Authorization` | `Bearer principal://acme/user/alice` |
| `X-Capabilities` | `read_resource,write_resource,execute_workflow` |
| `X-Principal-Name` | `Alice` |
| `X-Correlation-ID` | auto-generated UUID per request (override per call) |

## Synchronous usage

```python
from gabriel_sdk import GabrielClient, Credentials

creds = Credentials.for_principal(
    org="acme", principal_type="user", principal_id="alice",
    capabilities=["read_resource", "write_resource", "execute_workflow"],
)

with GabrielClient("http://localhost:8000", creds) as gabriel:
    # Health (no auth required)
    print(gabriel.health.check().status)

    # Universal Resource Model CRUD
    note = gabriel.resources.create("note", attributes={"body": "hello"})
    fetched = gabriel.resources.get(note.grn)
    page = gabriel.resources.list(resource_type="note")
    gabriel.resources.update(note.grn, attributes={"body": "edited"})
    gabriel.resources.delete(note.grn)

    # Documents — upload bytes, a path, or a file object
    doc = gabriel.documents.upload(
        b"file contents", filename="notes.txt", content_type="text/plain",
    )
    print(doc.content_hash, doc.content_pointer)

    # Agents (execute requires the execute_workflow capability)
    agent = gabriel.agents.create("helper", runtime="mock")
    state = gabriel.agents.execute(agent.grn, input={"prompt": "hi"})
    print(state.status, state.last_event)

    # Memory (organization-scoped)
    gabriel.memory.write("remember this", metadata={"tag": "demo"})

    # Events
    for event in gabriel.events.list().items:
        print(event.type, event.occurred_at)
```

## Asynchronous usage & live streaming

The async client mirrors the sync API and adds Server-Sent Event streaming:

```python
import asyncio
from gabriel_sdk import AsyncGabrielClient, Credentials

async def main():
    creds = Credentials.for_principal(
        org="acme", principal_type="user", principal_id="alice",
        capabilities=["read_resource"],
    )
    async with AsyncGabrielClient("http://localhost:8000", creds) as gabriel:
        # Live event stream (blocks; break to disconnect)
        async for event in gabriel.events.stream():
            print(event.type, event.resource_grn)

asyncio.run(main())
```

## Error handling

HTTP status codes map to a typed exception hierarchy so callers can react to
PEEL denials distinctly from missing resources:

```python
from gabriel_sdk import (
    GabrielError,            # base of everything
    GabrielConnectionError,  # network/timeout — Core unreachable
    APIError,                # base for any HTTP error response
    AuthenticationError,     # 401 — bad/missing token
    AuthorizationError,      # 403 — denied by PEEL
    NotFoundError,           # 404
    ConflictError,           # 409
    ValidationError,         # 422
    ServerError,             # 5xx
)

try:
    gabriel.agents.execute(grn, input={})
except AuthorizationError as exc:
    print("PEEL denied:", exc.message, "request_id:", exc.request_id)
```

Each error exposes `.status_code`, `.request_id`, `.message`, and
`.response_body`.

## What the SDK deliberately does *not* do

- No chat/agent personality or prompt logic (Application concern)
- No LLM calls or model orchestration
- No policy decisions — PEEL lives in Core; the SDK only forwards capabilities
- No local persistence or caching of tenant data

## Development

```bash
pip install -e ".[dev]"
pytest          # 41 tests, fully offline via httpx.MockTransport
```

The test suite uses `httpx.MockTransport`, so it never touches the network and
asserts header propagation, error mapping, multipart uploads, and SSE decoding.
