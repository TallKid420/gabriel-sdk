"""Credentials parsing and header construction."""
from __future__ import annotations

import pytest

from gabriel_sdk import Credentials


def test_for_principal_builds_token():
    creds = Credentials.for_principal(
        org="acme", principal_type="user", principal_id="alice",
        capabilities=["read_resource"],
    )
    assert creds.token == "principal://acme/user/alice"
    assert creds.organization == "acme"
    assert creds.principal_type == "user"
    assert creds.principal_id == "alice"


def test_invalid_token_rejected():
    with pytest.raises(ValueError):
        Credentials(token="not-a-principal")


def test_auth_headers_include_capabilities_and_name():
    creds = Credentials.for_principal(
        org="acme", principal_type="user", principal_id="alice",
        capabilities=["a", "b"], principal_name="Alice",
    )
    headers = creds.auth_headers()
    assert headers["Authorization"] == "Bearer principal://acme/user/alice"
    assert headers["X-Capabilities"] == "a,b"
    assert headers["X-Principal-Name"] == "Alice"


def test_auth_headers_omit_optional_when_absent():
    creds = Credentials.for_principal(
        org="acme", principal_type="service", principal_id="bot",
    )
    headers = creds.auth_headers()
    assert "X-Capabilities" not in headers
    assert "X-Principal-Name" not in headers


def test_with_capabilities_is_immutable():
    creds = Credentials.for_principal(
        org="acme", principal_type="user", principal_id="alice",
        capabilities=["read_resource"],
    )
    updated = creds.with_capabilities(["write_resource"])
    assert creds.capabilities == ("read_resource",)
    assert updated.capabilities == ("write_resource",)
    assert updated.token == creds.token
