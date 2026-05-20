"""
Fixtures partagées pour les tests Signacte.
Utilise SQLite en mémoire — aucune connexion PostgreSQL requise.
"""
import os

# Doit être défini AVANT tout import de l'application
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_signacte.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-signacte")
os.environ.setdefault("ENCRYPTION_KEY", "a" * 64)  # 32 bytes hex pour les tests

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.models.user import User, UserRole
from app.core.security import hash_password

TEST_DB_URL = "sqlite:///./test_signacte.db"

engine_test = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)
    if os.path.exists("test_signacte.db"):
        os.remove("test_signacte.db")


@pytest.fixture()
def db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db):
    from app.main import app
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def huissier_user(db):
    # Nettoyage préalable pour idempotence
    existing = db.query(User).filter(User.email == "huissier@test.fr").first()
    if existing:
        return existing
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
    return user


@pytest.fixture()
def partie_user(db):
    existing = db.query(User).filter(User.email == "partie@test.fr").first()
    if existing:
        return existing
    user = User(
        email="partie@test.fr",
        hashed_password=hash_password("password123"),
        full_name="Marie Partie",
        role=UserRole.partie,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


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
