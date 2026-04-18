from typing import Self

from pydantic import BaseModel, EmailStr, Field, model_validator


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)


class UserLogin(BaseModel):
    """Login with username or email and password."""

    username: str | None = Field(default=None, min_length=1, max_length=256)
    email: EmailStr | None = None
    password: str = Field(min_length=1, max_length=256)

    @model_validator(mode="after")
    def username_or_email(self) -> Self:
        if self.username is None and self.email is None:
            raise ValueError("Either username or email must be provided")
        return self

    def identifier(self) -> str:
        if self.email is not None:
            return self.email.strip().lower()
        assert self.username is not None
        return self.username.strip()


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
