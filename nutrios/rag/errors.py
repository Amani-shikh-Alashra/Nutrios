"""RAG-specific errors (no FastAPI imports)."""


class RagStoreNotReadyError(Exception):
    """Chroma collection is missing or the vector store path is unusable."""

    def __init__(self, message: str = "Nutrition RAG index is not ready.") -> None:
        super().__init__(message)


class RagIngestionError(Exception):
    """Failed to read source documents or write to Chroma."""
