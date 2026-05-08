from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import applications, documents, prep, rag

api_router = APIRouter()
api_router.include_router(applications.router, prefix="/applications", tags=["applications"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(rag.router, prefix="/rag", tags=["rag"])
api_router.include_router(prep.router, prefix="/prep", tags=["prep"])
