"""Tests d'authentification — register, login, refresh."""
import pytest


def test_register_success(client):
    resp = client.post("/auth/register", json={
        "email": "newuser@test.fr",
        "password": "securepwd123",
        "full_name": "Nouveau Utilisateur",
        "role": "partie",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["email"] == "newuser@test.fr"
    assert data["user"]["role"] == "partie"


def test_register_duplicate_email(client):
    payload = {
        "email": "dup@test.fr",
        "password": "password123",
        "full_name": "Dupont",
        "role": "partie",
    }
    client.post("/auth/register", json=payload)
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 409
    assert "Email" in resp.json()["detail"]


def test_register_short_password(client):
    resp = client.post("/auth/register", json={
        "email": "short@test.fr",
        "password": "abc",
        "full_name": "Court",
        "role": "partie",
    })
    assert resp.status_code == 422


def test_login_success(client, huissier_user):
    resp = client.post("/auth/login", json={
        "email": "huissier@test.fr",
        "password": "password123",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["user"]["role"] == "huissier"
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, huissier_user):
    resp = client.post("/auth/login", json={
        "email": "huissier@test.fr",
        "password": "mauvais",
    })
    assert resp.status_code == 401


def test_login_unknown_email(client):
    resp = client.post("/auth/login", json={
        "email": "inconnu@test.fr",
        "password": "password123",
    })
    assert resp.status_code == 401


def test_refresh_token(client, huissier_user):
    login = client.post("/auth/login", json={
        "email": "huissier@test.fr",
        "password": "password123",
    }).json()
    resp = client.post("/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_refresh_invalid_token(client):
    resp = client.post("/auth/refresh", json={"refresh_token": "invalid.token.here"})
    assert resp.status_code == 401


def test_get_me(client, huissier_token):
    resp = client.get("/users/me", headers={"Authorization": f"Bearer {huissier_token}"})
    assert resp.status_code == 200
    assert resp.json()["role"] == "huissier"


def test_get_me_unauthenticated(client):
    resp = client.get("/users/me")
    assert resp.status_code == 401
