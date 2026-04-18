from __future__ import annotations

import pytest
from app.database import get_client


def test_get_client_before_connect_raises() -> None:
    import app.database as database

    previous = database._client
    database._client = None
    try:
        with pytest.raises(RuntimeError, match="not initialized"):
            get_client()
    finally:
        database._client = previous
