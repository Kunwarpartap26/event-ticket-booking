import os

import psycopg
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.database import Base, get_db
from app.main import app
from app.core.security import create_access_token
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

TEST_URL = make_url(os.environ["DATABASE_URL"]).set(database="events_test")


@pytest.fixture(scope="session")
def engine():
    admin_url = TEST_URL.set(drivername="postgresql", database="postgres")
    with psycopg.connect(admin_url.render_as_string(hide_password=False), autocommit=True) as conn:
        if not conn.execute("SELECT 1 FROM pg_database WHERE datname = 'events_test'").fetchone():
            conn.execute("CREATE DATABASE events_test")
    return create_engine(TEST_URL)


@pytest.fixture
def client(engine):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    def test_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = test_db
    yield TestClient(app)
    app.dependency_overrides.clear()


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
