"""Request and response models for RAG search (retrieval-only, no LLM)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RagSearchRequest(BaseModel):
    """Body for semantic search over indexed nutrition text."""

    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User question in natural language (matched semantically, not keyword-only).",
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of text chunks to return.",
    )


class RagRetrievedChunk(BaseModel):
    """One chunk returned from the vector store."""

    chunk_id: str = Field(description="Stable id (source stem + chunk index) used at ingest time.")
    text: str = Field(description="Retrieved passage text.")
    source_file: str = Field(description="Original filename under the nutrition docs directory.")
    chunk_index: int = Field(description="Chunk order within that source file.")
    distance: float | None = Field(
        default=None,
        description="Similarity distance from Chroma (lower is typically closer; exact metric is model-dependent).",
    )


class RagSearchResponse(BaseModel):
    """Retrieved context only; no generated answer."""

    question: str = Field(description="Echo of the submitted question.")
    chunks: list[RagRetrievedChunk] = Field(default_factory=list)
