"""Structured outputs for the multi-agent nutrition pipeline."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from nutrios.schemas.nutrition_analysis import NutritionAnalysisResponse


class NutritionExpertAgentOutput(BaseModel):
    """Nutrition quality and macro balance focus."""

    macro_quality_notes: list[str] = Field(
        default_factory=list,
        description="Short notes on macro pattern vs goal (non-medical)",
        max_length=8,
    )
    balance_and_food_quality_tips: list[str] = Field(
        default_factory=list,
        description="Practical tips on balance, variety, minimally processed choices",
        max_length=8,
    )


class MealPlannerDayOutline(BaseModel):
    """One day in an optional multi-day sketch from the Meal Planner."""

    day: int = Field(ge=1, le=14, description="1-based index within the mini-plan")
    meals: list[str] = Field(
        default_factory=list,
        description="Meal slots for the day (e.g. breakfast / lunch / dinner)",
        max_length=12,
    )


class MealPlannerAgentOutput(BaseModel):
    """Practical meal planning and food ideas."""

    meal_ideas: list[str] = Field(
        default_factory=list,
        description="Concrete meal or snack ideas aligned with calorie/macros",
        max_length=10,
    )
    planning_tips: list[str] = Field(
        default_factory=list,
        description="Simple planning rules (prep, rotation, grocery anchors)",
        max_length=8,
    )
    multi_day_plan: list[MealPlannerDayOutline] | None = Field(
        default=None,
        description="When user provided plan_days, one entry per day with meal slots",
        max_length=14,
    )

    @field_validator("multi_day_plan", mode="before")
    @classmethod
    def _normalize_multi_day_plan(cls, value: object) -> object:
        if value is None or value == []:
            return None
        if isinstance(value, list) and len(value) > 14:
            return value[:14]
        return value


class HabitCoachAgentOutput(BaseModel):
    """Habits, sustainability, motivation, consistency."""

    habit_strategies: list[str] = Field(
        default_factory=list,
        description="Small repeatable behaviors that support the goal",
        max_length=8,
    )
    sustainability_and_consistency: list[str] = Field(
        default_factory=list,
        description="How to keep the plan realistic long term",
        max_length=8,
    )
    motivation_message: str = Field(
        default="",
        description="Brief supportive message (non-medical)",
        max_length=600,
    )


class HealthReviewerAgentOutput(BaseModel):
    """Safety, balance, and clarity pass on combined specialist output."""

    approved_highlights: list[str] = Field(
        default_factory=list,
        description="Key takeaways safe to emphasize to the user",
        max_length=10,
    )
    safety_and_clarity_notes: list[str] = Field(
        default_factory=list,
        description="Caveats, tone fixes, or encouragement to seek professionals when needed",
        max_length=8,
    )
    client_summary: str = Field(
        default="",
        description="Single cohesive paragraph for the end user",
        max_length=1200,
    )

    @field_validator("client_summary", mode="before")
    @classmethod
    def _coerce_client_summary(cls, value: object) -> str:
        """Groq occasionally nests the summary; normalize to a plain string."""
        if isinstance(value, str):
            return value
        if isinstance(value, dict):
            for key in ("text", "summary", "content", "body", "message"):
                inner = value.get(key)
                if isinstance(inner, str) and inner.strip():
                    return inner
        return str(value) if value is not None else ""


class MultiAgentNutritionResponse(NutritionAnalysisResponse):
    """Deterministic analysis plus specialist agents and a final reviewer."""

    rag_retrieved_sources: list[str] | None = Field(
        default=None,
        description="Unique RAG source filenames when retrieval ran (may be empty)",
    )
    rag_retrieved_chunk_count: int | None = Field(
        default=None,
        description="Number of RAG chunks retrieved for specialist agents",
    )
    nutrition_expert: NutritionExpertAgentOutput | None = Field(
        default=None,
        description="Macro and nutrition-quality perspective",
    )
    meal_planner: MealPlannerAgentOutput | None = Field(
        default=None,
        description="Meal planning and food suggestion perspective",
    )
    habit_coach: HabitCoachAgentOutput | None = Field(
        default=None,
        description="Habits, motivation, and consistency perspective",
    )
    health_reviewer: HealthReviewerAgentOutput | None = Field(
        default=None,
        description="Final reviewed, user-facing synthesis",
    )
    agent_errors: dict[str, str] = Field(
        default_factory=dict,
        description="Agent id -> short error when that agent could not complete (others may still succeed)",
    )
    pipeline_error: str | None = Field(
        default=None,
        description="Set when the whole pipeline cannot call Groq (e.g. missing API key)",
    )
