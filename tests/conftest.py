"""Shared pytest fixtures."""

from __future__ import annotations

import pytest
from api_client import APIClient


@pytest.fixture(scope="session")
def base_client():
    """Anonymous client (no auth token)."""
    with APIClient() as client:
        yield client


@pytest.fixture(scope="session")
def auth_client():
    """Authenticated client with Bearer token from login."""
    with APIClient() as client:
        client.login()
        yield client