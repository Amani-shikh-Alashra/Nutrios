"""
RAG layer: document loading, chunking, Chroma persistence, and retrieval.

Indexing: ``python -m nutrios.rag`` (from the repository root).
This package does not import FastAPI.
"""

from nutrios.rag.ingestion import ingest_nutrition_txt_files
from nutrios.rag.retrieval.nutrition_retrieval import retrieve_nutrition_chunks

__all__ = ["ingest_nutrition_txt_files", "retrieve_nutrition_chunks"]
