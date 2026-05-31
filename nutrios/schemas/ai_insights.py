"""Structured LLM outputs layered on top of deterministic nutrition analysis."""

from pydantic import BaseModel, Field

from nutrios.schemas.nutrition_analysis import NutritionAnalysisResponse


class NutritionAIInsights(BaseModel):
    """Short, personalized coaching copy derived from a prior numeric analysis."""

    recommendations: list[str] = Field(
        default_factory=list,
        description="2-5 concrete, actionable nutrition suggestions",
        max_length=8,
    )
    healthy_habits: list[str] = Field(
        default_factory=list,
        description="2-5 simple habit ideas that support the stated goal",
        max_length=8,
    )
    motivational_feedback: str = Field(
        default="",
        description="One brief encouraging paragraph (non-medical, coaching tone)",
        max_length=800,
    )


class NutritionFullAnalysisResponse(NutritionAnalysisResponse):
    """Deterministic analysis plus optional LLM-generated insights."""

    ai_insights: NutritionAIInsights | None = Field(
        default=None,
        description="Present when include_ai=true and the LLM call succeeded",
    )
    ai_error: str | None = Field(
        default=None,
        description="Populated when include_ai=true but insights could not be generated",
    )
    retrieved_sources: list[str] | None = Field(
        default=None,
        description="When include_ai=true and Groq is configured: unique source filenames from RAG (empty if none retrieved)",
    )
    retrieved_chunk_count: int | None = Field(
        default=None,
        description="When include_ai=true and Groq is configured: number of chunks retrieved for the LLM (0 if RAG unavailable)",
    )
