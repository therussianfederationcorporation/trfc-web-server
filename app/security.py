from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, cast

import bcrypt
from jose import JWTError, jwt

from app.config import Settings, get_settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def create_access_token(
    subject: str,
    *,
    settings: Settings | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    cfg = settings or get_settings()
    expire = datetime.now(UTC) + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=cfg.access_token_expire_minutes)
    )
    to_encode: dict[str, Any] = {"sub": subject, "exp": expire}
    return cast(str, jwt.encode(to_encode, cfg.jwt_secret_key, algorithm=cfg.jwt_algorithm))


def decode_access_token(token: str, *, settings: Settings | None = None) -> str | None:
    cfg = settings or get_settings()
    try:
        payload = cast(
            dict[str, Any],
            jwt.decode(token, cfg.jwt_secret_key, algorithms=[cfg.jwt_algorithm]),
        )
        sub_any = payload.get("sub")
        if sub_any is None:
            return None
        if not isinstance(sub_any, str):
            return None
        return sub_any
    except JWTError:
        return None
