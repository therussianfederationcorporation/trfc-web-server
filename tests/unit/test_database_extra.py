from __future__ import annotations

from unittest.mock import MagicMock

import app.database as database
import pytest


@pytest.mark.asyncio
async def test_close_mongo_connection_is_idempotent() -> None:
    previous = database._client
    database._client = MagicMock()
    try:
        await database.close_mongo_connection()
        assert database._client is None
        await database.close_mongo_connection()
        assert database._client is None
    finally:
        database._client = previous
