"""Configurable REST API client.

Point BASE_URL at any REST API and the framework adapts automatically.
"""

from __future__ import annotations

import os

import requests
from dotenv import load_dotenv

load_dotenv()


class APIClient:
    """Thin wrapper around requests.Session with base URL and auth support."""

    def __init__(self, base_url: str | None = None):
        self.base_url = (base_url or os.getenv("BASE_URL", "https://dummyjson.com")).rstrip("/")
        self.session = requests.Session()
        self._token: str | None = None

    # -- auth --

    def login(self, username: str | None = None, password: str | None = None) -> dict:
        username = username or os.getenv("API_USERNAME", "emilys")
        password = password or os.getenv("API_PASSWORD", "emilyspass")
        resp = self.session.post(f"{self.base_url}/auth/login", json={
            "username": username,
            "password": password,
        }, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        self._token = data.get("accessToken")
        if self._token:
            self.session.headers["Authorization"] = f"Bearer {self._token}"
        return data

    def set_token(self, token: str) -> None:
        self._token = token
        self.session.headers["Authorization"] = f"Bearer {token}"

    @property
    def token(self) -> str | None:
        return self._token

    # -- generic HTTP --

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.session.get(f"{self.base_url}{path}", timeout=30, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.session.post(f"{self.base_url}{path}", timeout=30, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self.session.put(f"{self.base_url}{path}", timeout=30, **kwargs)

    def patch(self, path: str, **kwargs) -> requests.Response:
        return self.session.patch(f"{self.base_url}{path}", timeout=30, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self.session.delete(f"{self.base_url}{path}", timeout=30, **kwargs)

    def close(self) -> None:
        self.session.close()

    # context-manager support

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()