"""Local embedding function shared by indexing and retrieval."""

from __future__ import annotations

from functools import lru_cache

from chromadb.utils import embedding_functions


@lru_cache
def get_local_embedding_function() -> embedding_functions.DefaultEmbeddingFunction:
    """Chroma's default ONNX MiniLM model (downloads once on first use)."""
    return embedding_functions.DefaultEmbeddingFunction()
