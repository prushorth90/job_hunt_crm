from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.rag.embedder import embed_query
from app.rag.search import search_chunks
from app.schemas.rag import RagChunkResult, RagSearchRequest, RagSearchResponse

router = APIRouter()


@router.post("/search", response_model=RagSearchResponse)
def rag_search(payload: RagSearchRequest, db: Session = Depends(get_db)):
    query_embedding = embed_query(payload.query)
    matches = search_chunks(db, company=payload.company, query_embedding=query_embedding, top_k=payload.top_k)

    results: list[RagChunkResult] = []
    for chunk, score in matches:
        results.append(
            RagChunkResult(
                chunk_id=chunk.id,
                document_id=chunk.document_id,
                chunk_index=chunk.chunk_index,
                score=score,
                text=chunk.text,
                metadata=chunk.chunk_metadata,
            )
        )

    return RagSearchResponse(company=payload.company, query=payload.query, results=results)
