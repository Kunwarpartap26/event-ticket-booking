"""Create the first admin: PYTHONPATH=backend python -m app.seed_admin"""
from getpass import getpass

from sqlalchemy.orm import Session

from app.core.database import Base, engine
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest
from app.services.auth_service import AuthService


def main() -> None:
    data = RegisterRequest(
        name="Admin", email=input("Admin email: "), password=getpass("Admin password: ")
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        AuthService(UserRepository(session)).seed_admin(data.name, data.email, data.password)
    print("Admin is ready")


if __name__ == "__main__":
    main()
