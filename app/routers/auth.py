from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database import get_database
from app.deps import get_current_user
from app.schemas.auth import Token, UserLogin, UserRegister
from app.schemas.user import UserPublic
from app.security import create_access_token
from app.services import user_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def register(body: UserRegister) -> UserPublic:
    db = get_database()
    try:
        user = await user_service.create_user(
            db["users"],
            username=body.username,
            email=str(body.email),
            password=body.password,
        )
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        ) from None
    return UserPublic(**user)


@router.post("/login", response_model=Token)
async def login(body: UserLogin) -> Token:
    db = get_database()
    user_doc = await user_service.authenticate_user(
        db["users"],
        body.identifier(),
        body.password,
    )
    if user_doc is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username/email or password",
        )
    token = create_access_token(str(user_doc["_id"]))
    return Token(access_token=token)


@router.get("/me", response_model=UserPublic)
async def read_me(
    current: Annotated[dict[str, Any], Depends(get_current_user)],
) -> UserPublic:
    return UserPublic(**current)
