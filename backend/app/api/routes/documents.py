from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Document, DocumentChunk
from app.rag.chunking import chunk_text
from app.rag.embedder import embed_texts
from app.rag.pdf_extract import extract_text_from_pdf
from app.rag.s3_store import get_object_bytes, put_pdf_bytes
from app.schemas.document import DocumentOut, IndexResult

router = APIRouter()


@router.post("/upload", response_model=DocumentOut)
def upload_document(
    company: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF uploads are supported in MVP")

    data = file.file.read()
    bucket, key = put_pdf_bytes(company=company, filename=file.filename, content_type=file.content_type, data=data)

    doc = Document(
        company=company,
        s3_bucket=bucket,
        s3_key=key,
        filename=file.filename,
        content_type=file.content_type,
        source_type="pdf_upload",
    )

    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("", response_model=list[DocumentOut])
def list_documents(company: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Document)
    if company:
        stmt = stmt.where(Document.company == company)
    docs = db.execute(stmt.order_by(Document.uploaded_at.desc())).scalars().all()
    return docs


@router.post("/{document_id}/index", response_model=IndexResult)
def index_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    pdf_bytes = get_object_bytes(bucket=doc.s3_bucket, key=doc.s3_key)
    try:
        text = extract_text_from_pdf(pdf_bytes)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Failed to extract text from PDF: {e}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No extractable text found in PDF (OCR not supported in MVP)")

    chunks = chunk_text(text)
    embeddings = embed_texts(chunks)

    # delete old chunks (reindex)
    db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()

    for i, (chunk_text_value, embedding) in enumerate(zip(chunks, embeddings, strict=True)):
        chunk = DocumentChunk(
            document_id=doc.id,
            company=doc.company,
            chunk_index=i,
            text=chunk_text_value,
            embedding=embedding,
            char_count=len(chunk_text_value),
            chunk_metadata={"filename": doc.filename},
        )
        db.add(chunk)

    db.commit()
    return IndexResult(document_id=doc.id, chunks_indexed=len(chunks))
