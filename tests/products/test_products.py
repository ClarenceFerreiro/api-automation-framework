"""Products endpoint tests: list, search, single, categories, CRUD."""

from __future__ import annotations

import pytest
from pydantic import BaseModel


pytestmark = [pytest.mark.products]


# -- schema models --

class ProductModel(BaseModel):
    id: int
    title: str
    price: float
    brand: str | None = None
    category: str
    thumbnail: str | None = None


class ProductListResponse(BaseModel):
    products: list[ProductModel]
    total: int
    skip: int
    limit: int


# -- smoke / read --

class TestProductRead:
    def test_list_products_default_pagination(self, base_client):
        r = base_client.get("/products")
        assert r.status_code == 200
        data = ProductListResponse(**r.json())
        assert data.total > 0
        assert len(data.products) == data.limit

    def test_list_products_custom_limit(self, base_client):
        r = base_client.get("/products?limit=5&skip=0")
        assert r.status_code == 200
        data = ProductListResponse(**r.json())
        assert len(data.products) == 5
        assert data.limit == 5

    def test_get_single_product(self, base_client):
        r = base_client.get("/products/1")
        assert r.status_code == 200
        product = ProductModel(**r.json())
        assert product.id == 1

    def test_get_nonexistent_product(self, base_client):
        r = base_client.get("/products/999999")
        assert r.status_code == 404

    def test_search_products(self, base_client):
        r = base_client.get("/products/search?q=phone")
        assert r.status_code == 200
        data = ProductListResponse(**r.json())
        assert data.total > 0

    def test_get_categories(self, base_client):
        r = base_client.get("/products/categories")
        assert r.status_code == 200
        categories = r.json()
        assert isinstance(categories, list)
        assert len(categories) > 0

    def test_get_products_by_category(self, base_client):
        r = base_client.get("/products/category/smartphones")
        assert r.status_code == 200
        data = ProductListResponse(**r.json())
        assert all(p.category == "smartphones" for p in data.products)


# -- schema validation --

class TestProductSchema:
    def test_product_schema_all_fields_valid(self, base_client):
        r = base_client.get("/products?limit=10")
        data = ProductListResponse(**r.json())
        for product in data.products:
            assert product.price >= 0
            assert len(product.title) > 0


# -- CRUD --

class TestProductCRUD:
    @pytest.mark.crud
    def test_create_product(self, auth_client):
        r = auth_client.post("/products/add", json={
            "title": "Test Product by Framework",
            "price": 99.99,
            "category": "test-category",
        })
        assert r.status_code == 201
        data = r.json()
        assert data["title"] == "Test Product by Framework"
        assert data["price"] == 99.99

    @pytest.mark.crud
    def test_update_product(self, auth_client):
        r = auth_client.put("/products/1", json={"price": 42.0})
        assert r.status_code == 200
        assert r.json()["price"] == 42.0

    @pytest.mark.crud
    def test_partial_update_product(self, auth_client):
        r = auth_client.patch("/products/1", json={"title": "Updated Title"})
        assert r.status_code == 200
        assert r.json()["title"] == "Updated Title"

    @pytest.mark.crud
    def test_delete_product(self, auth_client):
        create = auth_client.post("/products/add", json={"title": "To Delete", "price": 1.0})
        product_id = create.json()["id"]
        r = auth_client.delete(f"/products/{product_id}")
        # DummyJSON may return 200 (soft delete) or 404 (resource not persisted)
        assert r.status_code in (200, 204, 404)