from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.schemas.application import ApplicationOut
from app.schemas.contact import ContactOut
from app.schemas.interview import InterviewOut
from app.schemas.note import NoteOut
from app.schemas.rag import RagChunkResult


class PrepRequest(BaseModel):
    company: str
    query: str | None = None
    top_k: int = 5


class PrepResponse(BaseModel):
    company: str
    application: ApplicationOut | None
    contacts: list[ContactOut]
    notes: list[NoteOut]
    upcoming_interviews: list[InterviewOut]
    rag_results: list[RagChunkResult]
    generated_at: datetime
