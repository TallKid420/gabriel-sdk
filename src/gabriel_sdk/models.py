"""Typed response models mirroring the Gabriel Core gateway schemas.

These are intentionally permissive (extra fields ignored) so the SDK keeps
working if Core adds fields. They are plain data holders — no behavior.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class _Base(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Health(_Base):
    status: str


class Resource(_Base):
    grn: str
    resource_type: str | None = None
    state: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class ResourceList(_Base):
    items: list[Resource] = Field(default_factory=list)


class AgentState(_Base):
    grn: str
    status: str
    last_event: str


class Document(_Base):
    grn: str
    resource_type: str = "document"
    state: str
    filename: str
    media_type: str | None = None
    source_uri: str | None = None
    content_hash: str | None = None
    content_pointer: str | None = None
    byte_size: int | None = None
    event_id: str
    event_type: str


class Event(_Base):
    id: str
    type: str
    principal_id: str
    organization_id: str
    resource_grn: str | None = None
    occurred_at: datetime | None = None
    correlation_id: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EventList(_Base):
    items: list[Event] = Field(default_factory=list)


class MemoryEntry(_Base):
    id: str
    organization_id: str | None = None
    content: Any = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class DeleteResult(_Base):
    deleted: bool
    grn: str | None = None
    id: str | None = None
