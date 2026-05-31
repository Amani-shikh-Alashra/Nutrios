"""Shared typed values used across RAG ingestion and retrieval."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    """A slice of one source document, ready for embedding."""

    source_file: str
    chunk_index: int
    text: str

    def stable_chunk_id(self) -> str:
        stem = self.source_file.rsplit(".", 1)[0]
        return f"{stem}__{self.chunk_index}"


@dataclass(frozen=True)
class RetrievedNutritionChunk:
    """One semantic match from the nutrition knowledge collection."""

    chunk_id: str
    text: str
    source_file: str
    chunk_index: int
    distance: float | None
