"""Request and response models for deterministic nutrition analysis (no AI)."""

from enum import Enum

from pydantic import BaseModel, Field


class Gender(str, Enum):
    """Used only for BMR estimation; `other` uses a blended coefficient."""

    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class ActivityLevel(str, Enum):
    """Physical activity multiplier for TDEE (PAL)."""

    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very_active"


class NutritionGoal(str, Enum):
    """High-level calorie adjustment relative to maintenance."""

    LOSE = "lose"
    GAIN = "gain"
    MAINTAIN = "maintain"


class UserProfileInput(BaseModel):
    """Input for adult-oriented estimates (Mifflin–St Jeor + BMI)."""

    age: int = Field(ge=18, le=120, description="Adult age in years (18+ for this formula set)")
    gender: Gender = Field(description="Affects BMR constant in Mifflin–St Jeor")
    weight_kg: float = Field(ge=30, le=400, description="Body mass in kilograms")
    height_cm: float = Field(ge=80, le=250, description="Height in centimeters")
    activity_level: ActivityLevel = Field(description="Typical weekly activity pattern")
    goal: NutritionGoal = Field(description="Whether to aim below, at, or above maintenance calories")


class CookingTimePreference(str, Enum):
    """How much time the user prefers to spend cooking most days."""

    QUICK = "quick"
    MODERATE = "moderate"
    RELAXED = "relaxed"


class BudgetLevel(str, Enum):
    """Loose grocery / ingredient budget band for meal ideas."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class AgentAnalysisInput(UserProfileInput):
    """
    Extended profile for the multi-agent pipeline.

    Lifestyle fields are optional so requests that only send core ``UserProfileInput``
    fields remain valid.
    """

    meals_per_day: int | None = Field(
        default=None,
        ge=1,
        le=8,
        description="Preferred eating occasions per day (snacks may merge into meals)",
    )
    cooking_time: CookingTimePreference | None = Field(
        default=None,
        description="Typical time/effort available for cooking",
    )
    budget_level: BudgetLevel | None = Field(
        default=None,
        description="Rough grocery budget posture for suggestions",
    )
    disliked_foods: list[str] | None = Field(
        default=None,
        description="Foods or ingredients to avoid in suggestions",
    )
    dietary_restrictions: list[str] | None = Field(
        default=None,
        description="e.g. vegetarian, halal, kosher — educational suggestions only, not certification",
    )
    allergies: list[str] | None = Field(
        default=None,
        description="Allergens or foods to never suggest as ingredients",
    )
    plan_days: int | None = Field(
        default=None,
        ge=1,
        le=14,
        description="When set, meal planner may return a simple multi-day outline",
    )


class BmiResult(BaseModel):
    """Body mass index value and qualitative category."""

    value: float = Field(description="BMI (kg/m²), rounded for display")
    category: str = Field(description="WHO-style adult category label")


class MacroBreakdown(BaseModel):
    """Macronutrient targets derived from calorie target and simple ratios."""

    protein_g: float = Field(description="Protein grams per day")
    carbs_g: float = Field(description="Carbohydrate grams per day")
    fat_g: float = Field(description="Fat grams per day")
    protein_percent: float = Field(description="Percent of calories from protein")
    carbs_percent: float = Field(description="Percent of calories from carbohydrates")
    fat_percent: float = Field(description="Percent of calories from fat")


class NutritionAnalysisResponse(BaseModel):
    """Structured coaching-style summary (deterministic, not medical advice)."""

    bmi: BmiResult
    maintenance_calories: int = Field(
        description="Estimated TDEE (maintenance) in kcal/day before goal adjustment",
    )
    recommended_daily_calories: int = Field(
        description="Suggested daily calorie target after goal adjustment, in kcal/day",
    )
    macros: MacroBreakdown
    nutrition_notes: list[str] = Field(
        default_factory=list,
        description="Short, human-readable caveats and tips",
    )
