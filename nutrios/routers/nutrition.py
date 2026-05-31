"""Nutrition routes: deterministic analysis today; optional LLM insights."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from nutrios.core.config import Settings, get_settings
from nutrios.schemas.agent_analysis import MultiAgentNutritionResponse
from nutrios.schemas.ai_insights import NutritionFullAnalysisResponse
from nutrios.schemas.nutrition import NutritionPlaceholderResponse
from nutrios.schemas.nutrition_analysis import AgentAnalysisInput, UserProfileInput
from nutrios.services import multi_agent_nutrition_service, nutrition_service

router = APIRouter(prefix="/nutrition", tags=["nutrition"])


@router.get("/placeholder", response_model=NutritionPlaceholderResponse)
def nutrition_placeholder() -> NutritionPlaceholderResponse:
    """Temporary route to verify routing and schema wiring."""
    return nutrition_service.get_placeholder_status()


@router.post("/analyze", response_model=NutritionFullAnalysisResponse)
def analyze_nutrition(
    body: UserProfileInput,
    include_ai: Annotated[
        bool,
        Query(
            description=(
                "When true, requests LLM-generated coaching text grounded in the deterministic "
                "analysis; relevant knowledge excerpts are retrieved from Chroma when indexed "
                "(requires GROQ_API_KEY; run `python -m nutrios.rag` if retrieval is empty)."
            ),
        ),
    ] = False,
) -> NutritionFullAnalysisResponse:
    """Compute BMI, calorie estimate, and macro split; optionally attach AI insights."""
    return nutrition_service.analyze_profile(body, include_ai=include_ai)


@router.post("/agent-analysis", response_model=MultiAgentNutritionResponse)
def nutrition_agent_analysis(
    body: AgentAnalysisInput,
    settings: Annotated[Settings, Depends(get_settings)],
) -> MultiAgentNutritionResponse:
    """Run deterministic analysis, RAG context, specialist agents, and a final health reviewer."""
    return multi_agent_nutrition_service.run_multi_agent_nutrition_analysis(body, settings)


@router.post("/agent-analysis/stream")
def nutrition_agent_analysis_stream(
    body: AgentAnalysisInput,
    settings: Annotated[Settings, Depends(get_settings)],
) -> StreamingResponse:
    """Stream real Groq chunks for each agent and finish with the structured response."""
    return StreamingResponse(
        multi_agent_nutrition_service.stream_multi_agent_nutrition_analysis(body, settings),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
