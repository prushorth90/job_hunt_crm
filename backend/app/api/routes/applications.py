from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Application, Contact, Interview, Note
from app.schemas.application import ApplicationCreate, ApplicationOut, ApplicationUpdate
from app.schemas.contact import ContactCreate, ContactOut
from app.schemas.interview import InterviewCreate, InterviewOut
from app.schemas.note import NoteCreate, NoteOut

router = APIRouter()


@router.post("", response_model=ApplicationOut)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    app = Application(**payload.model_dump())
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


@router.get("", response_model=list[ApplicationOut])
def list_applications(db: Session = Depends(get_db)):
    apps = db.execute(select(Application).order_by(Application.updated_at.desc())).scalars().all()
    return apps


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db)):
    app = db.get(Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/{application_id}", response_model=ApplicationOut)
def update_application(application_id: int, payload: ApplicationUpdate, db: Session = Depends(get_db)):
    app = db.get(Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(app, k, v)

    db.add(app)
    db.commit()
    db.refresh(app)
    return app


@router.post("/{application_id}/contacts", response_model=ContactOut)
def add_contact(application_id: int, payload: ContactCreate, db: Session = Depends(get_db)):
    if not db.get(Application, application_id):
        raise HTTPException(status_code=404, detail="Application not found")

    contact = Contact(application_id=application_id, **payload.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.get("/{application_id}/contacts", response_model=list[ContactOut])
def list_contacts(application_id: int, db: Session = Depends(get_db)):
    if not db.get(Application, application_id):
        raise HTTPException(status_code=404, detail="Application not found")

    contacts = db.execute(select(Contact).where(Contact.application_id == application_id)).scalars().all()
    return contacts


@router.post("/{application_id}/notes", response_model=NoteOut)
def add_note(application_id: int, payload: NoteCreate, db: Session = Depends(get_db)):
    if not db.get(Application, application_id):
        raise HTTPException(status_code=404, detail="Application not found")

    note = Note(application_id=application_id, **payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/{application_id}/notes", response_model=list[NoteOut])
def list_notes(application_id: int, db: Session = Depends(get_db)):
    if not db.get(Application, application_id):
        raise HTTPException(status_code=404, detail="Application not found")

    notes = (
        db.execute(select(Note).where(Note.application_id == application_id).order_by(Note.created_at.desc()))
        .scalars()
        .all()
    )
    return notes


@router.post("/{application_id}/interviews", response_model=InterviewOut)
def add_interview(application_id: int, payload: InterviewCreate, db: Session = Depends(get_db)):
    if not db.get(Application, application_id):
        raise HTTPException(status_code=404, detail="Application not found")

    interview = Interview(application_id=application_id, **payload.model_dump())
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview


@router.get("/{application_id}/interviews", response_model=list[InterviewOut])
def list_interviews(application_id: int, db: Session = Depends(get_db)):
    if not db.get(Application, application_id):
        raise HTTPException(status_code=404, detail="Application not found")

    interviews = (
        db.execute(select(Interview).where(Interview.application_id == application_id).order_by(Interview.created_at.desc()))
        .scalars()
        .all()
    )
    return interviews
