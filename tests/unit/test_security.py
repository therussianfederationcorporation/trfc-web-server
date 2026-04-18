from __future__ import annotations

from datetime import timedelta

import pytest
from app.config import Settings
from app.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


def test_password_hash_round_trip() -> None:
    raw = "correct horse battery staple"
    hashed = get_password_hash(raw)
    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("wrong", hashed) is False


def test_jwt_encode_decode(settings: Settings) -> None:
    delta = timedelta(minutes=5)
    token = create_access_token("user-id-123", settings=settings, expires_delta=delta)
    assert decode_access_token(token, settings=settings) == "user-id-123"


def test_jwt_decode_invalid(settings: Settings) -> None:
    assert decode_access_token("not-a.jwt.token", settings=settings) is None


def test_jwt_decode_subject_not_string(settings: Settings) -> None:
    from datetime import UTC, datetime, timedelta

    from jose import jwt as jose_jwt

    token = jose_jwt.encode(
        {
            "sub": ["not", "a", "string"],
            "exp": datetime.now(UTC) + timedelta(minutes=5),
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token, settings=settings) is None


def test_jwt_decode_missing_subject(settings: Settings) -> None:
    from datetime import UTC, datetime, timedelta

    from jose import jwt as jose_jwt

    token = jose_jwt.encode(
        {"exp": datetime.now(UTC) + timedelta(minutes=5)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token, settings=settings) is None


@pytest.fixture
def settings() -> Settings:
    return Settings(
        mongodb_url="mongodb://127.0.0.1:27017",
        mongodb_database="trfc_test",
        jwt_secret_key="unit-test-secret-key-32chars-minimum___",
        jwt_algorithm="HS256",
        access_token_expire_minutes=30,
    )
