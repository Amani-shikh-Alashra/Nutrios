"""Character-based splitting with overlap (no extra dependencies)."""

from __future__ import annotations

from nutrios.rag.loaders.nutrition_txt import LoadedNutritionDocument
from nutrios.rag.types import TextChunk


def split_documents(
    documents: list[LoadedNutritionDocument],
    *,
    chunk_size: int,
    chunk_overlap: int,
) -> list[TextChunk]:
    """Split each document into overlapping character windows."""
    if chunk_size < 1:
        return []
    overlap = min(max(chunk_overlap, 0), max(chunk_size - 1, 0))
    step = max(chunk_size - overlap, 1)

    all_chunks: list[TextChunk] = []
    for doc in documents:
        all_chunks.extend(_split_one(doc.text, doc.source_file, chunk_size, step))
    return all_chunks


def _split_one(text: str, source_file: str, chunk_size: int, step: int) -> list[TextChunk]:
    stripped = text.strip()
    if not stripped:
        return []

    chunks: list[TextChunk] = []
    start = 0
    idx = 0
    n = len(stripped)
    while start < n:
        end = min(start + chunk_size, n)
        piece = stripped[start:end].strip()
        if piece:
            chunks.append(TextChunk(source_file=source_file, chunk_index=idx, text=piece))
            idx += 1
        if end >= n:
            break
        start += step
    return chunks
