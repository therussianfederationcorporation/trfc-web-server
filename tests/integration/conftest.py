from __future__ import annotations

import os

import pytest
from app.main import app
from fastapi.testclient import TestClient
from pymongo import MongoClient


@pytest.fixture(scope="session", autouse=True)
def _require_mongodb() -> None:
    try:
        client = MongoClient(os.environ["MONGODB_URL"], serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
    except Exception as exc:  # pragma: no cover — exercised when Mongo is down
        pytest.skip(f"MongoDB not reachable for integration tests: {exc}")


@pytest.fixture(autouse=True)
def _clean_collections() -> None:
    mongo = MongoClient(os.environ["MONGODB_URL"])
    db = mongo[os.environ["MONGODB_DATABASE"]]
    db["users"].delete_many({})
    db["form_submissions"].delete_many({})
    mongo.close()


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client
