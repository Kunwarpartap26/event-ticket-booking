import pytest

from app.core.security import decode_access_token
from app.services.auth_service import (
    AuthService,
    EmailAlreadyRegistered,
    InvalidCredentials,
)

PASSWORD = "Str0ng@pass"


class FakeUserRepository:
    def __init__(self):
        self.users = {}

    def get_by_email(self, email):
        return self.users.get(email)

    def add(self, user):
        user.id = len(self.users) + 1
        self.users[user.email] = user
        return user


@pytest.fixture
def service():
    return AuthService(FakeUserRepository())


def register(service, email="asha@example.com"):
    return service.register("Asha", email, PASSWORD)


def test_register_hashes_password(service):
    assert register(service).password_hash != PASSWORD


def test_register_creates_normal_user(service):
    assert register(service).role == "user"


def test_register_rejects_duplicate_email_ignoring_case(service):
    register(service)
    with pytest.raises(EmailAlreadyRegistered):
        register(service, "ASHA@example.com")


def test_login_returns_token_valid_for_60_minutes(service):
    user = register(service)
    claims = decode_access_token(service.login("asha@example.com", PASSWORD))
    assert claims["sub"] == str(user.id)
    assert claims["exp"] - claims["iat"] == 3600


@pytest.mark.parametrize(
    "email,password",
    [("asha@example.com", "Wrong@123"), ("nobody@example.com", PASSWORD)],
)
def test_login_rejects_bad_credentials(service, email, password):
    register(service)
    with pytest.raises(InvalidCredentials):
        service.login(email, password)
