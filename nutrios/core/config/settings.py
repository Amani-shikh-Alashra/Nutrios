"""Environment-driven settings (no secrets in code)."""

from functools import lru_cache

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Loads values from environment variables and optional `.env` file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="NUTRIOS_",
        extra="ignore",
    )

    env: str = "development"
    project_name: str = "NutriOS API"
    api_v1_prefix: str = "/api/v1"

    groq_api_key: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices("GROQ_API_KEY", "NUTRIOS_GROQ_API_KEY"),
        description="Groq API key for optional nutrition insight generation",
    )
    groq_model: str = Field(
        default="llama-3.3-70b-versatile",
        validation_alias=AliasChoices("GROQ_MODEL", "NUTRIOS_GROQ_MODEL"),
        description="Groq chat model id for nutrition insights",
    )
    groq_base_url: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GROQ_BASE_URL", "NUTRIOS_GROQ_BASE_URL"),
        description="Optional custom Groq API base URL (advanced)",
    )
    groq_timeout_seconds: float = Field(
        default=30.0,
        ge=5.0,
        le=120.0,
        validation_alias=AliasChoices(
            "GROQ_TIMEOUT_SECONDS",
            "NUTRIOS_GROQ_TIMEOUT_SECONDS",
        ),
        description="HTTP timeout for Groq requests",
    )

    nutrition_docs_path: str = Field(
        default="data/nutrition_docs",
        validation_alias=AliasChoices(
            "NUTRITION_DOCS_PATH",
            "NUTRIOS_NUTRITION_DOCS_PATH",
        ),
        description="Directory of plain-text nutrition knowledge files (relative to project root or absolute)",
    )
    chroma_persist_path: str = Field(
        default="data/chroma_db",
        validation_alias=AliasChoices(
            "CHROMA_PERSIST_PATH",
            "NUTRIOS_CHROMA_PERSIST_PATH",
        ),
        description="ChromaDB persistence directory (relative to project root or absolute)",
    )
    chroma_nutrition_collection: str = Field(
        default="nutrition_knowledge",
        validation_alias=AliasChoices(
            "CHROMA_NUTRITION_COLLECTION",
            "NUTRIOS_CHROMA_NUTRITION_COLLECTION",
        ),
        description="ChromaDB collection name for starter nutrition documents",
    )
    rag_chunk_size: int = Field(
        default=600,
        ge=200,
        le=4000,
        validation_alias=AliasChoices("RAG_CHUNK_SIZE", "NUTRIOS_RAG_CHUNK_SIZE"),
        description="Target maximum characters per stored text chunk",
    )
    rag_chunk_overlap: int = Field(
        default=120,
        ge=0,
        le=800,
        validation_alias=AliasChoices("RAG_CHUNK_OVERLAP", "NUTRIOS_RAG_CHUNK_OVERLAP"),
        description="Character overlap between consecutive chunks",
    )
    rag_insights_top_k: int = Field(
        default=3,
        ge=1,
        le=20,
        validation_alias=AliasChoices(
            "RAG_INSIGHTS_TOP_K",
            "NUTRIOS_RAG_INSIGHTS_TOP_K",
        ),
        description="Number of knowledge chunks to retrieve before LLM nutrition insights",
    )


@lru_cache
def get_settings() -> Settings:
    """Single cached settings instance for the process."""
    return Settings()


settings = get_settings()
