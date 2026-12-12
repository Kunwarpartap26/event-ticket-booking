from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import EmailAlreadyRegistered


class InvalidCredentials(Exception):
    pass


class AuthService:
    def __init__(self, users):
        self.users = users

    def register(self, name: str, email: str, password: str) -> User:
        email = email.lower()
        if self.users.get_by_email(email):
            raise EmailAlreadyRegistered
        user = User(name=name, email=email, password_hash=hash_password(password), role="user")
        return self.users.add(user)

    def login(self, email: str, password: str) -> str:
        user = self.users.get_by_email(email.lower())
        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentials
        return create_access_token(user.id)

    def seed_admin(self, name: str, email: str, password: str) -> User:
        email = email.lower()
        existing = self.users.get_by_email(email)
        if existing:
            if existing.role != "admin":
                raise EmailAlreadyRegistered
            return existing
        user = User(name=name, email=email, password_hash=hash_password(password), role="admin")
        return self.users.add(user)
