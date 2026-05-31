---
name: rag-builder
description: >-
  Guides ChromaDB-backed RAG design for NutriOS: document chunking, metadata,
  embedding choice assumptions, retrieval APIs, and keeping RAG isolated from
  HTTP routes. Use when indexing nutrition knowledge, building retrievers, or
  debugging retrieval quality.
---

# RAG builder (NutriOS)

## When to use

- Designing or changing ingestion, chunking, collections, or retrieval.
- Wiring ChromaDB behind a small internal interface (not from route handlers).

## Instructions

1. **Location**: Put embedding calls, vector store access, and chunk utilities under `rag/`.
2. **Interface**: Expose narrow functions (e.g. `search(query, k, filters) -> list[RetrievedChunk]`) with Pydantic or typed dataclasses for results.
3. **Metadata**: Store source, document id, section, and freshness in metadata for filtering and citations.
4. **Configuration**: Collection names, paths, and API keys come from settings/env — never hardcode.
5. **Services**: `services/` orchestrate “retrieve then pass context to agent”; `rag/` does not import FastAPI.
6. **Evaluation**: Note limitations in comments or docs (e.g. stale guidelines); suggest human review for medical-adjacent content.

## Checklist

- [ ] Retrieval returns enough context for the agent without dumping entire documents by default.
- [ ] Secrets and paths from environment/settings only.
