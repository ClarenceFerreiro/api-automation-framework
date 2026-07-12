"""Carts endpoint tests: list, single, user carts, CRUD."""

from __future__ import annotations

import pytest
from pydantic import BaseModel


pytestmark = [pytest.mark.carts]


class CartModel(BaseModel):
    id: int
    userId: int
    products: list[dict]
    total: float
    discountedTotal: float | None = None
    totalProducts: int
    totalQuantity: int


class CartListResponse(BaseModel):
    carts: list[CartModel]
    total: int
    skip: int
    limit: int


class TestCartRead:
    def test_list_carts_default(self, base_client):
        r = base_client.get("/carts")
        assert r.status_code == 200
        data = CartListResponse(**r.json())
        assert data.total > 0

    def test_list_carts_custom_limit(self, base_client):
        r = base_client.get("/carts?limit=3")
        assert r.status_code == 200
        data = CartListResponse(**r.json())
        assert len(data.carts) == 3

    def test_get_single_cart(self, base_client):
        r = base_client.get("/carts/1")
        assert r.status_code == 200
        cart = CartModel(**r.json())
        assert cart.id == 1

    def test_get_nonexistent_cart(self, base_client):
        r = base_client.get("/carts/999999")
        assert r.status_code == 404

    def test_get_user_carts(self, base_client):
        r = base_client.get("/carts/user/1")
        assert r.status_code == 200
        data = r.json()
        assert "carts" in data


class TestCartCRUD:
    @pytest.mark.crud
    def test_create_cart(self, auth_client):
        r = auth_client.post("/carts/add", json={
            "userId": 1,
            "products": [{"id": 1, "quantity": 2}],
        })
        assert r.status_code == 201
        data = r.json()
        assert data["userId"] == 1

    @pytest.mark.crud
    def test_update_cart(self, auth_client):
        r = auth_client.put("/carts/1", json={"total": 500})
        assert r.status_code == 200
        assert "id" in r.json()

    @pytest.mark.crud
    def test_delete_cart(self, auth_client):
        create = auth_client.post("/carts/add", json={
            "userId": 1,
            "products": [{"id": 1, "quantity": 1}],
        })
        cart_id = create.json()["id"]
        r = auth_client.delete(f"/carts/{cart_id}")
        # DummyJSON may return 200 (soft delete) or 404 (resource not persisted)
        assert r.status_code in (200, 204, 404)