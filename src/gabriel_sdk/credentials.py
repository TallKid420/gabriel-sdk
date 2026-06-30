"""Principal credentials and request-header construction.

The Gabriel Core gateway authenticates every request with a principal bearer
token and authorizes it with the principal's capabilities. The SDK propagates
both on every call:

    Authorization:    Bearer principal://<org>/<type>/<id>
    X-Capabilities:   <comma-separated capabilities>
    X-Principal-Name: <optional display name>
    X-Correlation-ID: <uuid, per-request unless overridden>

This module is the single source of truth for that contract so Application
code never hand-builds headers.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

_PRINCIPAL_RE = re.compile(r"^principal://(?P<org>[^/]+)/(?P<type>[^/]+)/(?P<id>[^/]+)$")


@dataclass(frozen=True)
class Credentials:
    """Immutable principal credentials used to authenticate to Core.

    Attributes:
        token: A principal token of the form ``principal://<org>/<type>/<id>``.
        capabilities: Capabilities the principal holds (e.g. ``"write_resource"``).
        principal_name: Optional human-friendly display name.
    """

    token: str
    capabilities: tuple[str, ...] = ()
    principal_name: str | None = None

    def __post_init__(self) -> None:
        if not _PRINCIPAL_RE.match(self.token):
            raise ValueError(
                "Invalid principal token. Expected format "
                "'principal://<org>/<type>/<id>', got: " + repr(self.token)
            )

    # ------------------------------------------------------------------
    # Constructors
    # ------------------------------------------------------------------
    @classmethod
    def for_principal(
        cls,
        *,
        org: str,
        principal_type: str,
        principal_id: str,
        capabilities: Iterable[str] = (),
        principal_name: str | None = None,
    ) -> "Credentials":
        """Build credentials from principal components."""
        token = f"principal://{org}/{principal_type}/{principal_id}"
        return cls(
            token=token,
            capabilities=tuple(capabilities),
            principal_name=principal_name,
        )

    # ------------------------------------------------------------------
    # Parsed components
    # ------------------------------------------------------------------
    @property
    def _match(self) -> re.Match[str]:
        match = _PRINCIPAL_RE.match(self.token)
        assert match is not None  # guaranteed by __post_init__
        return match

    @property
    def organization(self) -> str:
        return self._match.group("org")

    @property
    def principal_type(self) -> str:
        return self._match.group("type")

    @property
    def principal_id(self) -> str:
        return self._match.group("id")

    # ------------------------------------------------------------------
    # Header construction
    # ------------------------------------------------------------------
    def auth_headers(self) -> dict[str, str]:
        """Return the auth-related headers for a request."""
        headers: dict[str, str] = {"Authorization": f"Bearer {self.token}"}
        if self.capabilities:
            headers["X-Capabilities"] = ",".join(self.capabilities)
        if self.principal_name:
            headers["X-Principal-Name"] = self.principal_name
        return headers

    def with_capabilities(self, capabilities: Iterable[str]) -> "Credentials":
        """Return a copy with a different capability set (immutably)."""
        return Credentials(
            token=self.token,
            capabilities=tuple(capabilities),
            principal_name=self.principal_name,
        )
