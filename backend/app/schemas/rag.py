from __future__ import annotations

from pydantic import BaseModel


class RagSearchRequest(BaseModel):
    company: str
    query: str
    top_k: int = 5


class RagChunkResult(BaseModel):
    chunk_id: int
    document_id: int
    chunk_index: int
    score: float
    text: str
    metadata: dict


class RagSearchResponse(BaseModel):
    company: str
    query: str
    results: list[RagChunkResult]
