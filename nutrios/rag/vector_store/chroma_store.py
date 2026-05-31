"""ChromaDB persistence helpers for the nutrition starter collection."""

from __future__ import annotations

from pathlib import Path

import chromadb
from chromadb.api.models.Collection import Collection

from nutrios.core.config.settings import Settings
from nutrios.core.paths import project_root
from nutrios.rag.types import TextChunk
from nutrios.rag.vector_store.embeddings import get_local_embedding_function


def resolve_project_path(path_str: str) -> Path:
    """Resolve a path relative to the repository root when not absolute."""
    path = Path(path_str)
    if path.is_absolute():
        return path
    return project_root() / path


def get_nutrition_collection(settings: Settings, *, must_exist: bool) -> Collection:
    """Return the configured Chroma collection with the same embedding function used at index time."""
    persist = resolve_project_path(settings.chroma_persist_path)
    persist.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(persist))
    name = settings.chroma_nutrition_collection
    embedding_function = get_local_embedding_function()
    if must_exist:
        return client.get_collection(name=name, embedding_function=embedding_function)
    return client.get_or_create_collection(name=name, embedding_function=embedding_function)


def upsert_nutrition_chunks(settings: Settings, chunks: list[TextChunk]) -> None:
    """Replace vectors for the stable chunk ids derived from filenames and chunk order."""
    collection = get_nutrition_collection(settings, must_exist=False)
    if not chunks:
        return

    ids = [c.stable_chunk_id() for c in chunks]
    documents = [c.text for c in chunks]
    metadatas = [
        {
            "source_file": c.source_file,
            "chunk_index": c.chunk_index,
        }
        for c in chunks
    ]
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
