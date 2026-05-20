"""
Fixtures partagées pour les tests Signacte.
Utilise une base SQLite en mémoire pour l'isolation.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.models.user import User, UserRole
from app.core.security import hash_password

TEST_DB_URL = "sqlite:///./test_signacte.db"

engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db):
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def huissier_user(db):
    user = User(
        email="huissier@test.fr",
        hashed_password=hash_password("password123"),
        full_name="Jean Huissier",
        role=UserRole.huissier,
        official_number="HJ-75-001",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.delete(user)
    db.commit()


@pytest.fixture()
def partie_user(db):
    user = User(
        email="partie@test.fr",
        hashed_password=hash_password("password123"),
        full_name="Marie Partie",
        role=UserRole.partie,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.delete(user)
    db.commit()


@pytest.fixture()
def huissier_token(client, huissier_user):
    resp = client.post("/auth/login", json={
        "email": "huissier@test.fr",
        "password": "password123",
    })
    return resp.json()["access_token"]


@pytest.fixture()
def partie_token(client, partie_user):
    resp = client.post("/auth/login", json={
        "email": "partie@test.fr",
        "password": "password123",
    })
    return resp.json()["access_token"]
