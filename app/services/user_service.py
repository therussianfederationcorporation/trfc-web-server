from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorCollection

from app.security import get_password_hash, verify_password


def _user_public(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(doc["_id"]),
        "username": doc["username"],
        "email": doc["email"],
        "created_at": doc["created_at"],
    }


async def create_user(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    *,
    username: str,
    email: str,
    password: str,
) -> dict[str, Any]:
    now = datetime.now(UTC)
    doc = {
        "username": username.strip(),
        "email": email.strip().lower(),
        "hashed_password": get_password_hash(password),
        "created_at": now,
    }
    result = await collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _user_public(doc)


async def find_user_by_username(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    username: str,
) -> dict[str, Any] | None:
    return await collection.find_one({"username": username.strip()})


async def find_user_by_email(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    email: str,
) -> dict[str, Any] | None:
    return await collection.find_one({"email": email.strip().lower()})


async def find_user_by_login(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    login: str,
) -> dict[str, Any] | None:
    login_stripped = login.strip()
    lowered = login_stripped.lower()
    user = await find_user_by_username(collection, login_stripped)
    if user is not None:
        return user
    return await find_user_by_email(collection, lowered)


async def authenticate_user(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    login: str,
    password: str,
) -> dict[str, Any] | None:
    user = await find_user_by_login(collection, login)
    if user is None:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


async def get_user_by_id(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    user_id: str,
) -> dict[str, Any] | None:
    try:
        oid = ObjectId(user_id)
    except (InvalidId, TypeError):
        return None
    doc = await collection.find_one({"_id": oid})
    if doc is None:
        return None
    return _user_public(doc)
