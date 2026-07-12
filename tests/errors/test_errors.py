"""Error handling and edge-case tests."""

from __future__ import annotations

import pytest


pytestmark = [pytest.mark.errors]


class TestErrorHandling:
    def test_404_on_unknown_endpoint(self, base_client):
        r = base_client.get("/nonexistent-endpoint")
        assert r.status_code == 404

    def test_invalid_query_parameter(self, base_client):
        r = base_client.get("/products?limit=abc")
        assert r.status_code in (200, 400, 422)

    def test_negative_limit_returns_results_or_error(self, base_client):
        r = base_client.get("/products?limit=-1")
        assert r.status_code in (200, 400, 422)

    def test_zero_limit(self, base_client):
        r = base_client.get("/products?limit=0")
        assert r.status_code == 200
        data = r.json()
        # DummyJSON ignores limit=0 and returns all; assert structure only
        assert "products" in data

    def test_large_skip_value(self, base_client):
        r = base_client.get("/products?skip=99999&limit=5")
        assert r.status_code == 200
        data = r.json()
        assert len(data.get("products", [])) == 0

    def test_post_without_body(self, base_client):
        r = base_client.post("/products/add")
        # DummyJSON accepts empty body and creates a placeholder (201)
        assert r.status_code in (201, 400, 422)

    def test_put_on_nonexistent_resource(self, base_client):
        r = base_client.put("/products/999999", json={"price": 1.0})
        assert r.status_code in (404, 400)

    def test_method_not_allowed(self, base_client):
        r = base_client.patch("/products/categories")
        assert r.status_code in (400, 404, 405, 422)


class TestResponseFormat:
    def test_products_response_has_content_type_json(self, base_client):
        r = base_client.get("/products?limit=1")
        assert "application/json" in r.headers.get("content-type", "")

    def test_response_time_under_5_seconds(self, base_client):
        r = base_client.get("/products?limit=1")
        assert r.elapsed.total_seconds() < 5.0