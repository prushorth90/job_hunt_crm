from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ApplicationCreate(BaseModel):
    company: str
    role_title: str
    job_url: str | None = None
    job_description: str | None = None
    location: str | None = None
    stage: str = "applied"
    source: str | None = None


class ApplicationUpdate(BaseModel):
    role_title: str | None = None
    job_url: str | None = None
    job_description: str | None = None
    location: str | None = None
    stage: str | None = None
    source: str | None = None


class ApplicationOut(BaseModel):
    id: int
    company: str
    role_title: str
    job_url: str | None
    job_description: str | None
    location: str | None
    stage: str
    source: str | None
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}
