from __future__ import annotations

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk


def search_chunks(
    db: Session, *, company: str, query_embedding: list[float], top_k: int
) -> list[tuple[DocumentChunk, float]]:
    # cosine distance operator (<=>) returns smaller-is-better distance
    stmt: Select = (
        select(
            DocumentChunk,
            (DocumentChunk.embedding.cosine_distance(query_embedding)).label("distance"),
        )
        .where(DocumentChunk.company == company)
        .order_by("distance")
        .limit(top_k)
    )

    rows = db.execute(stmt).all()

    results: list[tuple[DocumentChunk, float]] = []
    for chunk, distance in rows:
        score = float(1.0 - distance)  # convert distance to similarity-ish score
        results.append((chunk, score))

    return results
