from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ContactCreate(BaseModel):
    name: str
    email: str | None = None
    role: str | None = None
    notes: str | None = None


class ContactOut(BaseModel):
    id: int
    application_id: int
    name: str
    email: str | None
    role: str | None
    notes: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
