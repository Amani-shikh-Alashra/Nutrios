"""Gather Chroma-backed context for nutrition insights (service-layer orchestration)."""

from __future__ import annotations

import logging

from nutrios.core.config.settings import Settings
from nutrios.prompts.nutrition_insights_rag import build_insights_retrieval_query
from nutrios.rag.errors import RagStoreNotReadyError
from nutrios.rag.retrieval.nutrition_retrieval import retrieve_nutrition_chunks
from nutrios.rag.types import RetrievedNutritionChunk
from nutrios.schemas.nutrition_analysis import NutritionAnalysisResponse, UserProfileInput

logger = logging.getLogger(__name__)


def _format_chunks_for_prompt(chunks: list[RetrievedNutritionChunk]) -> str:
    parts: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        label = chunk.source_file or "unknown_source"
        parts.append(f"[{i} | source: {label}]\n{chunk.text}")
    return "\n\n".join(parts)


def collect_context_for_nutrition_insights(
    profile: UserProfileInput,
    analysis: NutritionAnalysisResponse,
    settings: Settings,
) -> tuple[list[RetrievedNutritionChunk], str]:
    """
    Retrieve knowledge chunks and a prompt-ready block.

    Never raises: on any failure returns ([], "") so the LLM step can continue without RAG.
    """
    query = build_insights_retrieval_query(profile, analysis)
    try:
        chunks = retrieve_nutrition_chunks(
            query,
            settings=settings,
            top_k=settings.rag_insights_top_k,
        )
    except RagStoreNotReadyError:
        logger.info("Nutrition RAG index unavailable; continuing insights without retrieved context.")
        return [], ""
    except Exception:
        logger.warning("Nutrition RAG retrieval failed; continuing without retrieved context.", exc_info=True)
        return [], ""

    if not chunks:
        return [], ""

    return chunks, _format_chunks_for_prompt(chunks)


def rag_debug_from_chunks(chunks: list[RetrievedNutritionChunk]) -> tuple[list[str], int]:
    """Unique source filenames and chunk count for API debug fields."""
    sources = sorted({c.source_file for c in chunks if c.source_file})
    return sources, len(chunks)
