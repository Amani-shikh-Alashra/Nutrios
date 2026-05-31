"""Pure nutrition math (BMI, BMR, TDEE, macros) — no HTTP or persistence."""

from typing import Final

from nutrios.schemas.nutrition_analysis import (
    ActivityLevel,
    Gender,
    MacroBreakdown,
    NutritionGoal,
)

# Physical activity level multipliers applied to BMR (common textbook values).
_ACTIVITY_FACTORS: Final[dict[ActivityLevel, float]] = {
    ActivityLevel.SEDENTARY: 1.2,
    ActivityLevel.LIGHT: 1.375,
    ActivityLevel.MODERATE: 1.55,
    ActivityLevel.ACTIVE: 1.725,
    ActivityLevel.VERY_ACTIVE: 1.9,
}

# Simple macro splits by goal (percent of calories). Totals should be 100.
_MACRO_SPLITS: Final[dict[NutritionGoal, tuple[float, float, float]]] = {
    NutritionGoal.LOSE: (30.0, 40.0, 30.0),
    NutritionGoal.MAINTAIN: (25.0, 45.0, 30.0),
    NutritionGoal.GAIN: (25.0, 50.0, 25.0),
}

_KCAL_PER_G_PROTEIN: Final[float] = 4.0
_KCAL_PER_G_CARB: Final[float] = 4.0
_KCAL_PER_G_FAT: Final[float] = 9.0

# Rough deficit/surplus defaults (kcal/day) — simple coaching defaults, not clinical.
_LOSE_ADJUSTMENT: Final[int] = 400
_GAIN_ADJUSTMENT: Final[int] = 350

# Floor to avoid extreme low targets for adults (still not individualized medical advice).
MIN_ADULT_CALORIE_FLOOR: Final[int] = 1200


def compute_bmi(weight_kg: float, height_cm: float) -> float:
    """Return BMI (kg/m²)."""
    height_m = height_cm / 100.0
    return weight_kg / (height_m * height_m)


def classify_bmi(bmi: float) -> str:
    """WHO-style adult BMI categories (coarse labels)."""
    if bmi < 18.5:
        return "underweight"
    if bmi < 25:
        return "normal_weight"
    if bmi < 30:
        return "overweight"
    if bmi < 35:
        return "obesity_class_i"
    if bmi < 40:
        return "obesity_class_ii"
    return "obesity_class_iii"


def _bmr_mifflin_st_jeor(weight_kg: float, height_cm: float, age: int, gender: Gender) -> float:
    """Mifflin–St Jeor BMR in kcal/day."""
    base = 10.0 * weight_kg + 6.25 * height_cm - 5.0 * float(age)
    if gender is Gender.MALE:
        return base + 5.0
    if gender is Gender.FEMALE:
        return base - 161.0
    # Blended intercept for users who prefer not to use sex-specific constants.
    return base - 78.0


def estimate_tdee_kcal(
    weight_kg: float,
    height_cm: float,
    age: int,
    gender: Gender,
    activity: ActivityLevel,
) -> float:
    """Total daily energy expenditure ≈ BMR × activity factor."""
    bmr = _bmr_mifflin_st_jeor(weight_kg, height_cm, age, gender)
    factor = _ACTIVITY_FACTORS[activity]
    return bmr * factor


def apply_goal_to_calories(maintenance_kcal: float, goal: NutritionGoal) -> tuple[int, bool]:
    """Translate maintenance TDEE into a simple daily calorie target.

    Returns (target_kcal, was_clamped_to_minimum_floor).
    """
    if goal is NutritionGoal.LOSE:
        target = maintenance_kcal - float(_LOSE_ADJUSTMENT)
    elif goal is NutritionGoal.GAIN:
        target = maintenance_kcal + float(_GAIN_ADJUSTMENT)
    else:
        target = maintenance_kcal
    rounded = int(round(target))
    final = max(rounded, MIN_ADULT_CALORIE_FLOOR)
    return final, final > rounded


def compute_macro_breakdown(daily_calories: int, goal: NutritionGoal) -> MacroBreakdown:
    """Convert calorie target to grams using fixed percentage splits."""
    p_pct, c_pct, f_pct = _MACRO_SPLITS[goal]
    cal = float(daily_calories)
    protein_g = round((cal * (p_pct / 100.0)) / _KCAL_PER_G_PROTEIN, 1)
    carbs_g = round((cal * (c_pct / 100.0)) / _KCAL_PER_G_CARB, 1)
    fat_g = round((cal * (f_pct / 100.0)) / _KCAL_PER_G_FAT, 1)
    return MacroBreakdown(
        protein_g=protein_g,
        carbs_g=carbs_g,
        fat_g=fat_g,
        protein_percent=p_pct,
        carbs_percent=c_pct,
        fat_percent=f_pct,
    )
