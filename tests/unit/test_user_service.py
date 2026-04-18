from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from app.security import get_password_hash
from app.services import user_service
from bson import ObjectId


@pytest.mark.asyncio
async def test_create_user_returns_public_shape() -> None:
    oid = ObjectId()
    inserted: dict[str, object] = {}

    async def fake_insert_one(doc: dict[str, object]) -> object:
        inserted.update(doc)
        return type("R", (), {"inserted_id": oid})()

    collection = AsyncMock()
    collection.insert_one = fake_insert_one

    out = await user_service.create_user(
        collection,
        username="alice",
        email="alice@example.com",
        password="hunter2hunter2",
    )
    assert out["id"] == str(oid)
    assert out["username"] == "alice"
    assert out["email"] == "alice@example.com"
    assert "hashed_password" not in out
    assert inserted["username"] == "alice"
    assert inserted["email"] == "alice@example.com"


@pytest.mark.asyncio
async def test_authenticate_user_success_by_email() -> None:
    pwd = "secret-password-123"
    hashed = get_password_hash(pwd)
    uid = ObjectId()
    user_doc = {
        "_id": uid,
        "username": "bob",
        "email": "bob@example.com",
        "hashed_password": hashed,
    }

    collection = AsyncMock()
    collection.find_one = AsyncMock(side_effect=[None, user_doc])

    result = await user_service.authenticate_user(collection, "bob@example.com", pwd)
    assert result is not None
    assert result["_id"] == uid


@pytest.mark.asyncio
async def test_authenticate_user_wrong_password() -> None:
    pwd = "right"
    hashed = get_password_hash(pwd)
    user_doc = {
        "_id": ObjectId(),
        "username": "c",
        "email": "c@example.com",
        "hashed_password": hashed,
    }
    collection = AsyncMock()
    collection.find_one = AsyncMock(return_value=user_doc)

    assert await user_service.authenticate_user(collection, "c", "wrong") is None


@pytest.mark.asyncio
async def test_get_user_by_id_invalid() -> None:
    collection = AsyncMock()
    assert await user_service.get_user_by_id(collection, "not-an-objectid") is None
    collection.find_one.assert_not_called()


@pytest.mark.asyncio
async def test_get_user_by_id_missing_document() -> None:
    oid = ObjectId()
    collection = AsyncMock()
    collection.find_one = AsyncMock(return_value=None)
    assert await user_service.get_user_by_id(collection, str(oid)) is None


@pytest.mark.asyncio
async def test_get_user_by_id_found() -> None:
    oid = ObjectId()
    collection = AsyncMock()
    collection.find_one = AsyncMock(
        return_value={
            "_id": oid,
            "username": "d",
            "email": "d@example.com",
            "created_at": __import__("datetime").datetime.now(__import__("datetime").UTC),
        }
    )
    out = await user_service.get_user_by_id(collection, str(oid))
    assert out is not None
    assert out["id"] == str(oid)
