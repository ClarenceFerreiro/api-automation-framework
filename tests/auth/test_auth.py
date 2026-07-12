"""Authentication tests: login, token retrieval, current user, invalid credentials."""

from __future__ import annotations

import pytest


pytestmark = pytest.mark.auth


class TestLogin:
    def test_login_with_valid_credentials(self, base_client):
        r = base_client.post("/auth/login", json={
            "username": "emilys",
            "password": "emilyspass",
        })
        assert r.status_code == 200
        data = r.json()
        assert "accessToken" in data
        assert "refreshToken" in data
        assert data["username"] == "emilys"

    def test_login_with_invalid_password(self, base_client):
        r = base_client.post("/auth/login", json={
            "username": "emilys",
            "password": "wrongpass",
        })
        assert r.status_code in (400, 401)
        data = r.json()
        assert "invalid" in data.get("message", "").lower()

    def test_login_with_nonexistent_user(self, base_client):
        r = base_client.post("/auth/login", json={
            "username": "nobody",
            "password": "nope",
        })
        assert r.status_code in (400, 404)

    def test_login_missing_username(self, base_client):
        r = base_client.post("/auth/login", json={"password": "test"})
        assert r.status_code in (400, 422)

    def test_login_empty_payload(self, base_client):
        r = base_client.post("/auth/login", json={})
        assert r.status_code in (400, 422)


class TestCurrentUser:
    def test_get_current_user_with_token(self, auth_client):
        r = auth_client.get("/auth/me")
        assert r.status_code == 200
        data = r.json()
        assert "username" in data
        assert "email" in data

    def test_get_current_user_without_token(self, base_client):
        r = base_client.get("/auth/me")
        # DummyJSON may return 200 with limited data; assert it's not a crash
        assert r.status_code in (200, 401, 403)


class TestTokenRefresh:
    def test_refresh_token_returns_new_access_token(self, base_client):
        login = base_client.post("/auth/login", json={
            "username": "emilys",
            "password": "emilyspass",
        })
        refresh_token = login.json().get("refreshToken")
        assert refresh_token

        r = base_client.post("/auth/refresh", json={"refreshToken": refresh_token})
        assert r.status_code == 200
        data = r.json()
        assert "accessToken" in data
        assert "refreshToken" in data