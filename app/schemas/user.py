from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserPublic(BaseModel):
    id: str
    username: str
    email: EmailStr
    created_at: datetime
