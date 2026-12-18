"""Health check endpoint."""

import asyncio
from fastapi import APIRouter, Query

from backend.config import INDEX_PATH, METADATA_PATH, is_gemini_configured
from backend.schemas import HealthResponse
from backend.services.rag_service import rag_service

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def get_health(
    verify_rag: bool = Query(
        default=False,
        description="When true, lazily initializes the RAG engine and verifies FAISS index loading.",
    )
) -> HealthResponse:
    """Return service readiness without exposing environment secrets."""
    index_exists = INDEX_PATH.exists()
    metadata_exists = METADATA_PATH.exists()
    gemini_configured = is_gemini_configured()

    if verify_rag and not rag_service.is_loaded:
        try:
            await asyncio.to_thread(rag_service.ensure_loaded)
        except Exception:
            return HealthResponse(
                status="degraded",
                rag_loaded=False,
                index_exists=index_exists,
                metadata_exists=metadata_exists,
                gemini_configured=gemini_configured,
                indexed_vectors=None,
            )

    healthy = index_exists and metadata_exists and gemini_configured
    return HealthResponse(
        status="ok" if healthy else "degraded",
        rag_loaded=rag_service.is_loaded,
        index_exists=index_exists,
        metadata_exists=metadata_exists,
        gemini_configured=gemini_configured,
        indexed_vectors=rag_service.get_indexed_vector_count(),
    )
