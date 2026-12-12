import pytest
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

EVENT = {
    "code": "ROCK1",
    "name": "Rock Night",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2099-01-01T18:00:00Z",
    "price": "499.00",
    "seats_available": 100,
}


def auth_header(engine, create):
    with Session(engine) as session:
        service = AuthService(UserRepository(session))
        user = getattr(service, create)("Test", f"{create}@example.com", "Str0ng@pass")
        return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def admin(client, engine):
    return auth_header(engine, "seed_admin")


@pytest.fixture
def user(client, engine):
    return auth_header(engine, "register")


def test_admin_can_create_update_and_delete(client, admin):
    created = client.post("/api/events", json=EVENT, headers=admin)
    assert created.status_code == 201
    url = f"/api/events/{created.json()['id']}"

    updated = client.put(url, json={**EVENT, "name": "New name"}, headers=admin)
    assert updated.json()["name"] == "New name"

    assert client.delete(url, headers=admin).status_code == 204
    assert client.get("/api/events", headers=admin).json() == []


def test_duplicate_code_returns_409(client, admin):
    client.post("/api/events", json=EVENT, headers=admin)
    assert client.post("/api/events", json=EVENT, headers=admin).status_code == 409


def test_user_can_list_but_not_create(client, user):
    assert client.get("/api/events", headers=user).status_code == 200
    assert client.post("/api/events", json=EVENT, headers=user).status_code == 403


def test_list_requires_login(client):
    assert client.get("/api/events").status_code == 401
