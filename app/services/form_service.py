from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorCollection


async def store_form_submission(
    collection: AsyncIOMotorCollection[dict[str, Any]],
    *,
    fields: dict[str, Any],
    form_name: str | None,
) -> dict[str, Any]:
    now = datetime.now(UTC)
    name = (form_name or "").strip() or None
    doc = {
        "fields": fields,
        "form_name": name,
        "created_at": now,
    }
    result = await collection.insert_one(doc)
    return {
        "id": str(result.inserted_id),
        "form_name": doc["form_name"],
        "created_at": now,
    }
