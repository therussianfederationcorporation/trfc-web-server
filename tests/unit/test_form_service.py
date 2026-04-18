from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from app.services import form_service
from bson import ObjectId


@pytest.mark.asyncio
async def test_store_form_submission() -> None:
    oid = ObjectId()

    async def fake_insert_one(doc: dict[str, object]) -> object:
        assert doc["fields"] == {"q": 1, "nested": {"a": True}}
        assert doc["form_name"] == "contact"
        return type("R", (), {"inserted_id": oid})()

    collection = AsyncMock()
    collection.insert_one = fake_insert_one

    out = await form_service.store_form_submission(
        collection,
        fields={"q": 1, "nested": {"a": True}},
        form_name="contact",
    )
    assert out["id"] == str(oid)
    assert out["form_name"] == "contact"


@pytest.mark.asyncio
async def test_store_form_submission_blank_name_becomes_none() -> None:
    oid = ObjectId()
    collection = AsyncMock()
    collection.insert_one = AsyncMock(
        return_value=type("R", (), {"inserted_id": oid})(),
    )

    out = await form_service.store_form_submission(collection, fields={}, form_name="   ")
    assert out["form_name"] is None
