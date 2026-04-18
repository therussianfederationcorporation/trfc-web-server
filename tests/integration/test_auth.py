from __future__ import annotations

from fastapi.testclient import TestClient


def test_register_login_me_flow(client: TestClient) -> None:
    reg = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "longpassword123",
        },
    )
    assert reg.status_code == 201
    body = reg.json()
    assert body["username"] == "testuser"
    assert body["email"] == "testuser@example.com"

    login = client.post(
        "/auth/login",
        json={"email": "testuser@example.com", "password": "longpassword123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "testuser@example.com"


def test_register_conflict_duplicate_username(client: TestClient) -> None:
    assert (
        client.post(
            "/auth/register",
            json={
                "username": "same",
                "email": "a1@example.com",
                "password": "longpassword123",
            },
        ).status_code
        == 201
    )
    dup = client.post(
        "/auth/register",
        json={
            "username": "same",
            "email": "a2@example.com",
            "password": "longpassword123",
        },
    )
    assert dup.status_code == 409


def test_register_conflict_duplicate_email(client: TestClient) -> None:
    payload = {
        "username": "user_one",
        "email": "dup@example.com",
        "password": "longpassword123",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    payload2 = {
        "username": "user_two",
        "email": "dup@example.com",
        "password": "longpassword123",
    }
    conflict = client.post("/auth/register", json=payload2)
    assert conflict.status_code == 409


def test_login_invalid_credentials(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "username": "x",
            "email": "x@example.com",
            "password": "longpassword123",
        },
    )
    bad = client.post(
        "/auth/login",
        json={"username": "x", "password": "wrongpassword"},
    )
    assert bad.status_code == 401


def test_me_without_token(client: TestClient) -> None:
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_invalid_token(client: TestClient) -> None:
    response = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert response.status_code == 401


def test_me_non_bearer_scheme(client: TestClient) -> None:
    response = client.get("/auth/me", headers={"Authorization": "Basic Zm9vOmJhcg=="})
    assert response.status_code == 401


def test_login_with_username(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "username": "uname",
            "email": "uname@example.com",
            "password": "longpassword123",
        },
    )
    login = client.post(
        "/auth/login",
        json={"username": "uname", "password": "longpassword123"},
    )
    assert login.status_code == 200
