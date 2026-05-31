"""Semantic search over indexed nutrition chunks (retrieval only)."""

from __future__ import annotations

import logging

from nutrios.core.config.settings import Settings
from nutrios.rag.errors import RagStoreNotReadyError
from nutrios.rag.types import RetrievedNutritionChunk
from nutrios.rag.vector_store.chroma_store import get_nutrition_collection

logger = logging.getLogger(__name__)


def retrieve_nutrition_chunks(
    question: str,
    *,
    settings: Settings,
    top_k: int,
) -> list[RetrievedNutritionChunk]:
    """Return the top-k most similar chunks for a free-text question."""
    try:
        collection = get_nutrition_collection(settings, must_exist=True)
    except Exception as exc:  # noqa: BLE001 - surfaced as a clear client error
        logger.warning("Nutrition Chroma collection unavailable: %s", exc)
        raise RagStoreNotReadyError(
            "Nutrition knowledge is not indexed yet. Run: python -m nutrios.rag.run_index"
        ) from exc

    raw = collection.query(
        query_texts=[question],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    documents = raw.get("documents") or [[]]
    metadatas = raw.get("metadatas") or [[]]
    distances = raw.get("distances") or [[]]
    ids = raw.get("ids") or [[]]

    row_docs = documents[0] if documents else []
    row_meta = metadatas[0] if metadatas else []
    row_dist = distances[0] if distances else []
    row_ids = ids[0] if ids else []

    if not row_docs:
        return []

    results: list[RetrievedNutritionChunk] = []
    for i, text in enumerate(row_docs):
        if text is None or str(text).strip() == "":
            continue
        meta = row_meta[i] if i < len(row_meta) else None
        dist = row_dist[i] if i < len(row_dist) else None
        cid = row_ids[i] if i < len(row_ids) else f"unknown_{i}"
        source = str(meta.get("source_file", "")) if isinstance(meta, dict) else ""
        raw_idx = meta.get("chunk_index") if isinstance(meta, dict) else None
        chunk_index = int(raw_idx) if raw_idx is not None else i
        distance_f = float(dist) if dist is not None else None
        results.append(
            RetrievedNutritionChunk(
                chunk_id=str(cid),
                text=str(text),
                source_file=source,
                chunk_index=chunk_index,
                distance=distance_f,
            )
        )
    return results
