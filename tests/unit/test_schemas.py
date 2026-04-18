from __future__ import annotations

import pytest
from app.schemas.auth import UserLogin, UserRegister
from pydantic import ValidationError


def test_user_login_username_only() -> None:
    body = UserLogin(username="alice", password="x")
    assert body.identifier() == "alice"


def test_user_login_email_only() -> None:
    body = UserLogin(email="alice@example.com", password="x")
    assert body.identifier() == "alice@example.com"


def test_user_login_requires_identifier() -> None:
    with pytest.raises(ValidationError):
        UserLogin(password="only")


def test_user_register_pattern() -> None:
    with pytest.raises(ValidationError):
        UserRegister(username="bad name", email="a@b.com", password="12345678")
