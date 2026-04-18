from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class FormSubmissionCreate(BaseModel):
    """Arbitrary form fields as string keys with JSON-serializable values."""

    fields: dict[str, Any] = Field(default_factory=dict)
    form_name: str | None = Field(default=None, max_length=256)


class FormSubmissionResponse(BaseModel):
    id: str
    form_name: str | None
    created_at: datetime
