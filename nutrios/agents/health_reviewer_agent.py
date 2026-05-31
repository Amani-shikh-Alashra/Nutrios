"""Health Reviewer agent runner."""

from __future__ import annotations

import logging
from typing import Any

from nutrios.agents.groq_json import AgentGroqError, complete_agent_json
from nutrios.agents.prompts import health_reviewer as prompt_mod
from nutrios.core.config.settings import Settings
from nutrios.schemas.agent_analysis import HealthReviewerAgentOutput

logger = logging.getLogger(__name__)

AGENT_ID = "health_reviewer"


def run_safe(
    *,
    analysis: dict[str, Any],
    profile: dict[str, Any],
    rag_context: str | None,
    specialist_payload: dict[str, Any],
    settings: Settings,
) -> HealthReviewerAgentOutput | None:
    try:
        return complete_agent_json(
            settings,
            system_prompt=prompt_mod.SYSTEM_PROMPT,
            user_message=prompt_mod.build_user_message(
                analysis, profile, rag_context, specialist_payload
            ),
            response_model=HealthReviewerAgentOutput,
            temperature=0.35,
        )
    except AgentGroqError as exc:
        logger.warning("Health Reviewer agent failed: %s", exc)
        return None
