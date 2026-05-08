from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Application, Contact, Interview, Note
from app.rag.embedder import embed_query
from app.rag.search import search_chunks
from app.schemas.application import ApplicationOut
from app.schemas.contact import ContactOut
from app.schemas.interview import InterviewOut
from app.schemas.note import NoteOut
from app.schemas.prep import PrepRequest, PrepResponse
from app.schemas.rag import RagChunkResult

router = APIRouter()


@router.post("", response_model=PrepResponse)
def build_prep_pack(payload: PrepRequest, db: Session = Depends(get_db)):
    # Prefer the most recently updated application for the company.
    application = (
        db.execute(
            select(Application)
            .where(Application.company == payload.company)
            .order_by(Application.updated_at.desc())
            .limit(1)
        )
        .scalars()
        .first()
    )

    contacts: list[ContactOut] = []
    notes: list[NoteOut] = []
    upcoming_interviews: list[InterviewOut] = []

    if application:
        contacts = (
            db.execute(select(Contact).where(Contact.application_id == application.id).order_by(Contact.created_at.desc()))
            .scalars()
            .all()
        )
        notes = (
            db.execute(select(Note).where(Note.application_id == application.id).order_by(Note.created_at.desc()))
            .scalars()
            .all()
        )
        now = datetime.now(UTC)
        upcoming_interviews = (
            db.execute(
                select(Interview)
                .where(Interview.application_id == application.id)
                .where(Interview.scheduled_at.is_not(None))
                .where(Interview.scheduled_at >= now)
                .order_by(Interview.scheduled_at.asc())
            )
            .scalars()
            .all()
        )

    rag_results: list[RagChunkResult] = []
    if payload.query:
        query_embedding = embed_query(payload.query)
        matches = search_chunks(db, company=payload.company, query_embedding=query_embedding, top_k=payload.top_k)
        for chunk, score in matches:
            rag_results.append(
                RagChunkResult(
                    chunk_id=chunk.id,
                    document_id=chunk.document_id,
                    chunk_index=chunk.chunk_index,
                    score=score,
                    text=chunk.text,
                    metadata=chunk.chunk_metadata,
                )
            )

    return PrepResponse(
        company=payload.company,
        application=ApplicationOut.model_validate(application) if application else None,
        contacts=[ContactOut.model_validate(c) for c in contacts],
        notes=[NoteOut.model_validate(n) for n in notes],
        upcoming_interviews=[InterviewOut.model_validate(i) for i in upcoming_interviews],
        rag_results=rag_results,
        generated_at=datetime.now(UTC),
    )
