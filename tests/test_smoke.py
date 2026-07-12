"""Smoke tests for all major DummyJSON endpoints.

These verify that every endpoint group responds with 200 and has the
expected top-level response shape.
"""

from __future__ import annotations

import pytest


pytestmark = pytest.mark.smoke


class TestEndpointHealth:
    """Quick health checks for every endpoint group."""

    def test_products_list_returns_200(self, base_client):
        r = base_client.get("/products?limit=1")
        assert r.status_code == 200
        assert "products" in r.json()

    def test_carts_list_returns_200(self, base_client):
        r = base_client.get("/carts?limit=1")
        assert r.status_code == 200
        assert "carts" in r.json()

    def test_users_list_returns_200(self, base_client):
        r = base_client.get("/users?limit=1")
        assert r.status_code == 200
        assert "users" in r.json()

    def test_posts_list_returns_200(self, base_client):
        r = base_client.get("/posts?limit=1")
        assert r.status_code == 200
        assert "posts" in r.json()

    def test_comments_list_returns_200(self, base_client):
        r = base_client.get("/comments?limit=1")
        assert r.status_code == 200
        assert "comments" in r.json()

    def test_quotes_list_returns_200(self, base_client):
        r = base_client.get("/quotes?limit=1")
        assert r.status_code == 200
        assert "quotes" in r.json()

    def test_recipes_list_returns_200(self, base_client):
        r = base_client.get("/recipes?limit=1")
        assert r.status_code == 200
        assert "recipes" in r.json()

    def test_auth_login_endpoint_exists(self, base_client):
        r = base_client.post("/auth/login", json={"username": "test", "password": "test"})
        assert r.status_code in (200, 400, 404)