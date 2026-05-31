"""RAG routes: retrieval-only (no LLM generation)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from nutrios.core.config import Settings, get_settings
from nutrios.rag.errors import RagStoreNotReadyError
from nutrios.schemas.rag import RagSearchRequest, RagSearchResponse
from nutrios.services import rag_search_service

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/search", response_model=RagSearchResponse)
def rag_search(
    body: RagSearchRequest,
    settings: Annotated[Settings, Depends(get_settings)],
) -> RagSearchResponse:
    """Return the most relevant nutrition knowledge chunks for a question."""
    try:
        return rag_search_service.search_nutrition_knowledge(body, settings)
    except RagStoreNotReadyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
