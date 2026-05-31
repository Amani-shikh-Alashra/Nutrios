"""Nutrition use cases: orchestration over schemas and pure calculations."""

from nutrios.core.config import get_settings
from nutrios.schemas.ai_insights import NutritionFullAnalysisResponse
from nutrios.schemas.nutrition import NutritionPlaceholderResponse
from nutrios.schemas.nutrition_analysis import (
    BmiResult,
    Gender,
    NutritionAnalysisResponse,
    NutritionGoal,
    UserProfileInput,
)
from nutrios.services import llm_service, nutrition_calculations, nutrition_rag_context


def get_placeholder_status() -> NutritionPlaceholderResponse:
    """Returns a typed stub until real nutrition workflows are added."""
    return NutritionPlaceholderResponse(
        message="Nutrition coaching is not implemented yet.",
        implemented=False,
    )


def analyze_profile(
    profile: UserProfileInput,
    *,
    include_ai: bool = False,
) -> NutritionFullAnalysisResponse:
    """Run BMI, calories, macros, and optionally attach LLM-generated insights."""
    core = compute_core_analysis(profile)
    if not include_ai:
        return NutritionFullAnalysisResponse(
            **core.model_dump(),
            ai_insights=None,
            ai_error=None,
            retrieved_sources=None,
            retrieved_chunk_count=None,
        )

    settings = get_settings()
    if settings.groq_api_key is None:
        return NutritionFullAnalysisResponse(
            **core.model_dump(),
            ai_insights=None,
            ai_error=(
                "AI insights are unavailable: set GROQ_API_KEY in the environment "
                "or .env file."
            ),
            retrieved_sources=None,
            retrieved_chunk_count=None,
        )

    rag_chunks, rag_prompt_block = nutrition_rag_context.collect_context_for_nutrition_insights(
        profile,
        core,
        settings,
    )
    retrieved_sources, retrieved_chunk_count = nutrition_rag_context.rag_debug_from_chunks(rag_chunks)

    try:
        insights = llm_service.generate_nutrition_insights(
            core,
            settings,
            rag_context=rag_prompt_block or None,
        )
        return NutritionFullAnalysisResponse(
            **core.model_dump(),
            ai_insights=insights,
            ai_error=None,
            retrieved_sources=retrieved_sources,
            retrieved_chunk_count=retrieved_chunk_count,
        )
    except llm_service.NutritionInsightGenerationError as exc:
        return NutritionFullAnalysisResponse(
            **core.model_dump(),
            ai_insights=None,
            ai_error=str(exc),
            retrieved_sources=retrieved_sources,
            retrieved_chunk_count=retrieved_chunk_count,
        )


def compute_core_analysis(profile: UserProfileInput) -> NutritionAnalysisResponse:
    """Deterministic BMI, calories, macros, and notes (shared by /analyze and agent pipelines)."""
    return _compute_core_analysis(profile)


def _compute_core_analysis(profile: UserProfileInput) -> NutritionAnalysisResponse:
    bmi_value = nutrition_calculations.compute_bmi(profile.weight_kg, profile.height_cm)
    bmi_rounded = round(bmi_value, 1)
    category = nutrition_calculations.classify_bmi(bmi_value)

    maintenance = nutrition_calculations.estimate_tdee_kcal(
        profile.weight_kg,
        profile.height_cm,
        profile.age,
        profile.gender,
        profile.activity_level,
    )
    maintenance_int = int(round(maintenance))
    recommended, hit_floor = nutrition_calculations.apply_goal_to_calories(
        maintenance,
        profile.goal,
    )
    macros = nutrition_calculations.compute_macro_breakdown(recommended, profile.goal)

    notes = _build_notes(profile, bmi_rounded, hit_floor)

    return NutritionAnalysisResponse(
        bmi=BmiResult(value=bmi_rounded, category=category),
        maintenance_calories=maintenance_int,
        recommended_daily_calories=recommended,
        macros=macros,
        nutrition_notes=notes,
    )


def _build_notes(
    profile: UserProfileInput,
    bmi_value: float,
    hit_calorie_floor: bool,
) -> list[str]:
    """Short coaching-style caveats (deterministic, not personalized medical advice)."""
    notes: list[str] = [
        "These numbers are educational estimates only - not medical advice or a diagnosis.",
        "Weight, height, and activity are self-reported; real needs vary with genetics and hormones.",
    ]
    if profile.gender is Gender.OTHER:
        notes.append(
            "BMR uses a blended sex-neutral constant; a clinician can refine this with better data.",
        )
    if bmi_value < 18.5:
        notes.append("BMI is low; prioritize health professional guidance before aggressive deficits.")
    if bmi_value >= 30:
        notes.append("Higher BMI ranges benefit from clinician-supported plans beyond generic targets.")
    if profile.goal is NutritionGoal.LOSE:
        notes.append(
            "Fat-loss default uses a moderate daily deficit; adjust gradually based on weekly weight trend.",
        )
    if hit_calorie_floor:
        notes.append(
            f"Target was raised to the {nutrition_calculations.MIN_ADULT_CALORIE_FLOOR} kcal/day safety floor; "
            "seek supervision before going lower.",
        )
    return notes
