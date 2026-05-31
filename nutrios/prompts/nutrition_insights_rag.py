"""Retrieval query shaping for nutrition insights (strings only; no I/O)."""

from nutrios.schemas.nutrition_analysis import NutritionAnalysisResponse, UserProfileInput


def build_insights_retrieval_query(
    profile: UserProfileInput,
    analysis: NutritionAnalysisResponse,
) -> str:
    """Build a short natural-language query aligned with the profile and analysis (for embedding search)."""
    m = analysis.macros
    base = (
        "General nutrition education for an adult with "
        f"goal {profile.goal.value}, activity {profile.activity_level.value}, "
        f"BMI category {analysis.bmi.category}, "
        f"about {analysis.recommended_daily_calories} kcal/day, "
        f"macros near {round(m.protein_g)}g protein, {round(m.carbs_g)}g carbs, {round(m.fat_g)}g fat."
    )
    extras: list[str] = []
    restrictions = getattr(profile, "dietary_restrictions", None)
    if restrictions:
        extras.append("Dietary context: " + "; ".join(str(x) for x in restrictions[:6] if str(x).strip()))
    allergies = getattr(profile, "allergies", None)
    if allergies:
        extras.append("Avoid suggesting: " + "; ".join(str(x) for x in allergies[:6] if str(x).strip()))
    disliked = getattr(profile, "disliked_foods", None)
    if disliked:
        extras.append("Dislikes: " + "; ".join(str(x) for x in disliked[:6] if str(x).strip()))
    if extras:
        base += " " + " ".join(extras)
    return base
