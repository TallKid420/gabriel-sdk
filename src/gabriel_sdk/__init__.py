"""Gabriel SDK — the thin, typed client for the Gabriel Core platform.

The SDK is a transport layer only: it authenticates with a principal token,
propagates capabilities and a correlation id, and maps Core's HTTP responses
to typed models and exceptions. It contains no business, chat, or LLM logic —
that belongs to the Application (Desktop) layer.
"""
from __future__ import annotations

from gabriel_sdk.client import AsyncGabrielClient, GabrielClient
from gabriel_sdk.credentials import Credentials
from gabriel_sdk.exceptions import (
    APIError,
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    GabrielConnectionError,
    GabrielError,
    NotFoundError,
    ServerError,
    ValidationError,
)
from gabriel_sdk.models import (
    AgentState,
    DeleteResult,
    Document,
    Event,
    EventList,
    Health,
    MemoryEntry,
    Resource,
    ResourceList,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # Clients
    "GabrielClient",
    "AsyncGabrielClient",
    # Credentials
    "Credentials",
    # Models
    "Health",
    "Resource",
    "ResourceList",
    "AgentState",
    "Document",
    "Event",
    "EventList",
    "MemoryEntry",
    "DeleteResult",
    # Exceptions
    "GabrielError",
    "GabrielConnectionError",
    "APIError",
    "AuthenticationError",
    "AuthorizationError",
    "NotFoundError",
    "ConflictError",
    "ValidationError",
    "ServerError",
]
