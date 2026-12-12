import pytest
from pydantic import ValidationError

from app.schemas.auth import RegisterRequest


def register_with(password: str) -> RegisterRequest:
    return RegisterRequest(name="Asha", email="asha@example.com", password=password)


def test_accepts_strong_password():
    assert register_with("Str0ng@pass").password == "Str0ng@pass"


@pytest.mark.parametrize(
    "password",
    [
        "Ab1@xyz",  # too short
        "STR0NG@PASS",  # no lowercase
        "str0ng@pass",  # no uppercase
        "Strong@pass",  # no number
        "Str0ngpass",  # no symbol
        "Aa1@" + "x" * 69,  # over 72 bytes
    ],
)
def test_rejects_weak_password(password):
    with pytest.raises(ValidationError):
        register_with(password)
