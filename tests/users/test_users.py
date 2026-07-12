"""Users endpoint tests: list, single, search, CRUD."""

from __future__ import annotations

import pytest
from pydantic import BaseModel


pytestmark = [pytest.mark.users]


class UserModel(BaseModel):
    id: int
    firstName: str
    lastName: str
    email: str
    username: str


class UserListResponse(BaseModel):
    users: list[UserModel]
    total: int
    skip: int
    limit: int


class TestUserRead:
    def test_list_users_default(self, base_client):
        r = base_client.get("/users")
        assert r.status_code == 200
        data = UserListResponse(**r.json())
        assert data.total > 0

    def test_list_users_custom_limit(self, base_client):
        r = base_client.get("/users?limit=5")
        assert r.status_code == 200
        data = UserListResponse(**r.json())
        assert len(data.users) == 5

    def test_get_single_user(self, base_client):
        r = base_client.get("/users/1")
        assert r.status_code == 200
        user = UserModel(**r.json())
        assert user.id == 1

    def test_get_nonexistent_user(self, base_client):
        r = base_client.get("/users/999999")
        assert r.status_code == 404

    def test_search_users_by_name(self, base_client):
        r = base_client.get("/users/search?q=emily")
        assert r.status_code == 200
        data = UserListResponse(**r.json())
        assert data.total > 0


class TestUserCRUD:
    @pytest.mark.crud
    def test_create_user(self, auth_client):
        r = auth_client.post("/users/add", json={
            "firstName": "Test",
            "lastName": "User",
            "email": "testuser@example.com",
            "username": "testuser_qa",
        })
        assert r.status_code == 201
        data = r.json()
        assert data["firstName"] == "Test"

    @pytest.mark.crud
    def test_update_user(self, auth_client):
        r = auth_client.put("/users/1", json={"firstName": "Updated"})
        assert r.status_code == 200
        assert r.json()["firstName"] == "Updated"

    @pytest.mark.crud
    def test_delete_user(self, auth_client):
        create = auth_client.post("/users/add", json={
            "firstName": "ToDelete",
            "lastName": "X",
            "email": "del@example.com",
            "username": "del_user",
        })
        user_id = create.json()["id"]
        r = auth_client.delete(f"/users/{user_id}")
        # DummyJSON may return 200 (soft delete) or 404 (resource not persisted)
        assert r.status_code in (200, 204, 404)