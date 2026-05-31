"""Pydantic models for HTTP and (later) structured AI outputs."""

from nutrios.schemas.ai_insights import NutritionAIInsights, NutritionFullAnalysisResponse
from nutrios.schemas.health import HealthResponse
from nutrios.schemas.nutrition import NutritionPlaceholderResponse
from nutrios.schemas.agent_analysis import (
    HabitCoachAgentOutput,
    HealthReviewerAgentOutput,
    MealPlannerAgentOutput,
    MealPlannerDayOutline,
    MultiAgentNutritionResponse,
    NutritionExpertAgentOutput,
)
from nutrios.schemas.nutrition_analysis import (
    ActivityLevel,
    AgentAnalysisInput,
    BmiResult,
    BudgetLevel,
    CookingTimePreference,
    Gender,
    MacroBreakdown,
    NutritionAnalysisResponse,
    NutritionGoal,
    UserProfileInput,
)
from nutrios.schemas.rag import RagRetrievedChunk, RagSearchRequest, RagSearchResponse

__all__ = [
    "ActivityLevel",
    "AgentAnalysisInput",
    "BmiResult",
    "BudgetLevel",
    "CookingTimePreference",
    "Gender",
    "HealthResponse",
    "HabitCoachAgentOutput",
    "HealthReviewerAgentOutput",
    "MacroBreakdown",
    "MealPlannerAgentOutput",
    "MealPlannerDayOutline",
    "MultiAgentNutritionResponse",
    "NutritionAIInsights",
    "NutritionAnalysisResponse",
    "NutritionExpertAgentOutput",
    "NutritionFullAnalysisResponse",
    "NutritionGoal",
    "NutritionPlaceholderResponse",
    "RagRetrievedChunk",
    "RagSearchRequest",
    "RagSearchResponse",
    "UserProfileInput",
]
