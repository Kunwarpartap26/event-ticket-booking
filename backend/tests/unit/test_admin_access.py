import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.models.user import User
from app.routers.dependencies import get_user_repository, require_admin
from app.services.auth_service import AuthService, EmailAlreadyRegistered

PASSWORD = "Str0ng@pass"


class FakeUserRepository:
    def __init__(self):
        self.users = {}

    def get_by_email(self, email):
        return self.users.get(email)

    def get_by_id(self, user_id):
        return next((u for u in self.users.values() if u.id == user_id), None)

    def add(self, user):
        user.id = len(self.users) + 1
        self.users[user.email] = user
        return user


@pytest.fixture
def users():
    return FakeUserRepository()


@pytest.fixture
def client(users):
    app = FastAPI()

    @app.get("/admin-only")
    def admin_only(admin: User = Depends(require_admin)):
        return {"id": admin.id}

    app.dependency_overrides[get_user_repository] = lambda: users
    return TestClient(app)


def call_as(client, user_id):
    token = create_access_token(user_id)
    return client.get("/admin-only", headers={"Authorization": f"Bearer {token}"})


def test_admin_is_allowed(client, users):
    admin = AuthService(users).seed_admin("Admin", "admin@example.com", PASSWORD)
    assert call_as(client, admin.id).status_code == 200


def test_normal_user_gets_403(client, users):
    user = AuthService(users).register("Asha", "asha@example.com", PASSWORD)
    assert call_as(client, user.id).status_code == 403


def test_missing_token_gets_401(client):
    assert client.get("/admin-only").status_code == 401


def test_invalid_token_gets_401(client):
    response = client.get("/admin-only", headers={"Authorization": "Bearer nonsense"})
    assert response.status_code == 401


def test_unknown_user_gets_401(client):
    assert call_as(client, 999).status_code == 401


def test_seeding_twice_creates_one_admin(users):
    service = AuthService(users)
    first = service.seed_admin("Admin", "admin@example.com", PASSWORD)
    second = service.seed_admin("Admin", "Admin@example.com", PASSWORD)

    assert first.role == "admin"
    assert second.id == first.id
    assert len(users.users) == 1


def test_seed_does_not_promote_a_normal_user(users):
    service = AuthService(users)
    service.register("Asha", "asha@example.com", PASSWORD)

    with pytest.raises(EmailAlreadyRegistered):
        service.seed_admin("Admin", "asha@example.com", PASSWORD)
