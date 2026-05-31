"""End-to-end ingestion: load files, chunk, embed, persist in Chroma."""

from __future__ import annotations

from nutrios.core.config.settings import Settings
from nutrios.rag.chunking.text_split import split_documents
from nutrios.rag.errors import RagIngestionError
from nutrios.rag.loaders.nutrition_txt import load_nutrition_txts
from nutrios.rag.vector_store.chroma_store import resolve_project_path, upsert_nutrition_chunks


def ingest_nutrition_txt_files(settings: Settings) -> int:
    """Load `data/nutrition_docs`, chunk, upsert into Chroma. Returns chunk count."""
    docs_dir = resolve_project_path(settings.nutrition_docs_path)
    try:
        documents = load_nutrition_txts(docs_dir)
    except FileNotFoundError as exc:
        raise RagIngestionError(str(exc)) from exc

    if not documents:
        raise RagIngestionError(f"No non-empty .txt documents found under {docs_dir}")

    chunks = split_documents(
        documents,
        chunk_size=settings.rag_chunk_size,
        chunk_overlap=settings.rag_chunk_overlap,
    )
    if not chunks:
        raise RagIngestionError("Chunking produced no segments; check file contents.")

    upsert_nutrition_chunks(settings, chunks)
    return len(chunks)
