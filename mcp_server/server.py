from __future__ import annotations

import os
import sys
from datetime import UTC, datetime

# Reuse backend code (settings, models, DB engine)
BACKEND_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_PATH not in sys.path:
    sys.path.insert(0, BACKEND_PATH)

from mcp.server.fastmcp import FastMCP  # type: ignore
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Application, Contact, Interview, Note
from app.rag.embedder import embed_query
from app.rag.search import search_chunks

mcp = FastMCP("job-hunt-crm")


@mcp.tool()
def crm_get_application(company: str) -> dict:
    """Get the most recently updated application for a company."""
    with SessionLocal() as db:
        app = (
            db.execute(
                select(Application)
                .where(Application.company == company)
                .order_by(Application.updated_at.desc())
                .limit(1)
            )
            .scalars()
            .first()
        )
        if not app:
            return {"company": company, "application": None}

        return {
            "company": company,
            "application": {
                "id": app.id,
                "company": app.company,
                "role_title": app.role_title,
                "job_url": app.job_url,
                "job_description": app.job_description,
                "location": app.location,
                "stage": app.stage,
                "source": app.source,
                "created_at": app.created_at.isoformat(),
                "updated_at": (app.updated_at.isoformat() if app.updated_at else None),
            },
        }


@mcp.tool()
def crm_list_contacts(application_id: int) -> list[dict]:
    """List contacts for an application."""
    with SessionLocal() as db:
        contacts = (
            db.execute(select(Contact).where(Contact.application_id == application_id).order_by(Contact.created_at.desc()))
            .scalars()
            .all()
        )
        return [
            {
                "id": c.id,
                "application_id": c.application_id,
                "name": c.name,
                "email": c.email,
                "role": c.role,
                "notes": c.notes,
                "created_at": c.created_at.isoformat(),
            }
            for c in contacts
        ]


@mcp.tool()
def crm_list_notes(application_id: int) -> list[dict]:
    """List notes for an application."""
    with SessionLocal() as db:
        notes = (
            db.execute(select(Note).where(Note.application_id == application_id).order_by(Note.created_at.desc()))
            .scalars()
            .all()
        )
        return [
            {
                "id": n.id,
                "application_id": n.application_id,
                "content": n.content,
                "created_at": n.created_at.isoformat(),
            }
            for n in notes
        ]


@mcp.tool()
def crm_list_upcoming_interviews(company: str) -> list[dict]:
    """List upcoming interviews for the most-recent application at a company."""
    with SessionLocal() as db:
        app = (
            db.execute(
                select(Application)
                .where(Application.company == company)
                .order_by(Application.updated_at.desc())
                .limit(1)
            )
            .scalars()
            .first()
        )
        if not app:
            return []

        now = datetime.now(UTC)
        interviews = (
            db.execute(
                select(Interview)
                .where(Interview.application_id == app.id)
                .where(Interview.scheduled_at.is_not(None))
                .where(Interview.scheduled_at >= now)
                .order_by(Interview.scheduled_at.asc())
            )
            .scalars()
            .all()
        )

        return [
            {
                "id": i.id,
                "application_id": i.application_id,
                "interview_type": i.interview_type,
                "scheduled_at": (i.scheduled_at.isoformat() if i.scheduled_at else None),
                "timezone": i.timezone,
                "interviewer_names": i.interviewer_names,
                "notes": i.notes,
                "created_at": i.created_at.isoformat(),
            }
            for i in interviews
        ]


@mcp.tool()
def rag_search(company: str, query: str, top_k: int = 5) -> dict:
    """Vector search over indexed document chunks for a company."""
    with SessionLocal() as db:
        query_embedding = embed_query(query)
        matches = search_chunks(db, company=company, query_embedding=query_embedding, top_k=top_k)
        return {
            "company": company,
            "query": query,
            "results": [
                {
                    "chunk_id": c.id,
                    "document_id": c.document_id,
                    "chunk_index": c.chunk_index,
                    "score": score,
                    "text": c.text,
                    "metadata": c.chunk_metadata,
                }
                for c, score in matches
            ],
        }


if __name__ == "__main__":
    mcp.run()
