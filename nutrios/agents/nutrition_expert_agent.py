"""Nutrition Expert agent runner."""

from __future__ import annotations

import logging
from typing import Any

from nutrios.agents.groq_json import AgentGroqError, complete_agent_json
from nutrios.agents.prompts import nutrition_expert as prompt_mod
from nutrios.core.config.settings import Settings
from nutrios.schemas.agent_analysis import NutritionExpertAgentOutput

logger = logging.getLogger(__name__)

AGENT_ID = "nutrition_expert"


def run_safe(
    *,
    analysis: dict[str, Any],
    profile: dict[str, Any],
    rag_context: str | None,
    settings: Settings,
) -> NutritionExpertAgentOutput | None:
    try:
        return complete_agent_json(
            settings,
            system_prompt=prompt_mod.SYSTEM_PROMPT,
            user_message=prompt_mod.build_user_message(analysis, profile, rag_context),
            response_model=NutritionExpertAgentOutput,
            temperature=0.5,
        )
    except AgentGroqError as exc:
        logger.warning("Nutrition Expert agent failed: %s", exc)
        return None
