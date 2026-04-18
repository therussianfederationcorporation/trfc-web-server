from __future__ import annotations

import os

from fastapi.testclient import TestClient
from pymongo import MongoClient


def test_me_after_user_deleted(client: TestClient) -> None:
    reg = client.post(
        "/auth/register",
        json={
            "username": "deleteme",
            "email": "deleteme@example.com",
            "password": "longpassword123",
        },
    )
    assert reg.status_code == 201
    login = client.post(
        "/auth/login",
        json={"username": "deleteme", "password": "longpassword123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    mongo = MongoClient(os.environ["MONGODB_URL"])
    mongo[os.environ["MONGODB_DATABASE"]]["users"].delete_many({})
    mongo.close()

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 401
    assert me.json()["detail"] == "User not found"
