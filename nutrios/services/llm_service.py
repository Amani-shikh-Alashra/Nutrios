"""LLM-backed coaching copy built on top of deterministic nutrition analysis."""

from __future__ import annotations

import logging

from nutrios.core.config.settings import Settings
from nutrios.prompts.nutrition_insights import (
    NUTRITION_INSIGHTS_SYSTEM_PROMPT,
    build_nutrition_insights_user_message,
)
from nutrios.schemas.ai_insights import NutritionAIInsights
from nutrios.schemas.nutrition_analysis import NutritionAnalysisResponse
from nutrios.services.groq_client import create_groq_client

logger = logging.getLogger(__name__)


class NutritionInsightGenerationError(Exception):
    """Raised when the provider returns unusable content or the call fails."""


def generate_nutrition_insights(
    analysis: NutritionAnalysisResponse,
    settings: Settings,
    *,
    rag_context: str | None = None,
) -> NutritionAIInsights:
    """Call the configured LLM to produce structured coaching text.

    ``rag_context`` is optional plain text from RAG; when omitted or empty, the model uses analysis only.
    """
    client = create_groq_client(settings)
    if client is None:
        raise NutritionInsightGenerationError("Groq client is not configured")

    user_message = build_nutrition_insights_user_message(
        analysis.model_dump(mode="json"),
        rag_context=rag_context,
    )

    try:
        completion = client.chat.completions.create(
            model=settings.groq_model,
            temperature=0.6,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": NUTRITION_INSIGHTS_SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
        )
    except Exception as exc:  # noqa: BLE001 - mapped to HTTP-safe message upstream
        logger.exception("Groq chat completion failed for nutrition insights")
        raise NutritionInsightGenerationError("LLM provider request failed") from exc

    choice = completion.choices[0].message.content
    if not choice:
        logger.error("Groq returned empty content for nutrition insights")
        raise NutritionInsightGenerationError("LLM returned an empty response")

    try:
        return NutritionAIInsights.model_validate_json(choice)
    except Exception as exc:
        logger.exception("Failed to parse nutrition insights JSON from model")
        raise NutritionInsightGenerationError("LLM response was not valid structured JSON") from exc
