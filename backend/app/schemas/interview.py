from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class InterviewCreate(BaseModel):
    interview_type: str = "technical"
    scheduled_at: datetime | None = None
    timezone: str | None = None
    interviewer_names: str | None = None
    notes: str | None = None


class InterviewOut(BaseModel):
    id: int
    application_id: int
    interview_type: str
    scheduled_at: datetime | None
    timezone: str | None
    interviewer_names: str | None
    notes: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
