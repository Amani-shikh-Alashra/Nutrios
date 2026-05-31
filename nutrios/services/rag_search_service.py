"""RAG search orchestration for HTTP layer."""

from __future__ import annotations

from nutrios.core.config.settings import Settings
from nutrios.rag.retrieval.nutrition_retrieval import retrieve_nutrition_chunks
from nutrios.schemas.rag import RagRetrievedChunk, RagSearchRequest, RagSearchResponse


def search_nutrition_knowledge(body: RagSearchRequest, settings: Settings) -> RagSearchResponse:
    """Run semantic retrieval over indexed nutrition chunks."""
    hits = retrieve_nutrition_chunks(
        body.question.strip(),
        settings=settings,
        top_k=body.top_k,
    )
    chunks = [
        RagRetrievedChunk(
            chunk_id=h.chunk_id,
            text=h.text,
            source_file=h.source_file,
            chunk_index=h.chunk_index,
            distance=h.distance,
        )
        for h in hits
    ]
    return RagSearchResponse(question=body.question, chunks=chunks)
