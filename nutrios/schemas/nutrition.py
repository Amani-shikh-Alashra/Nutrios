"""Nutrition-related API models (expand when features land)."""

from pydantic import BaseModel, Field


class NutritionPlaceholderResponse(BaseModel):
    """Stub response until coaching logic and AI are implemented."""

    message: str = Field(description="Human-readable status")
    implemented: bool = Field(
        default=False,
        description="False until real nutrition logic exists",
    )
