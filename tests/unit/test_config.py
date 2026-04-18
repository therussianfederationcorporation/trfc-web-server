from __future__ import annotations

import pytest
from app.config import Settings
from pydantic import ValidationError


def test_settings_valid() -> None:
    s = Settings(
        mongodb_url="mongodb://localhost:27017",
        mongodb_database="trfc",
        jwt_secret_key="a-valid-secret-key-with-enough-length",
    )
    assert s.mongodb_database == "trfc"
    assert s.jwt_algorithm == "HS256"


def test_settings_rejects_empty_jwt_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(
            mongodb_url="mongodb://localhost:27017",
            mongodb_database="trfc",
            jwt_secret_key="",
        )
