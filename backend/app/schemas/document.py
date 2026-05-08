from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    company: str
    source_type: str
    s3_bucket: str
    s3_key: str
    filename: str
    content_type: str | None
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class IndexResult(BaseModel):
    document_id: int
    chunks_indexed: int
