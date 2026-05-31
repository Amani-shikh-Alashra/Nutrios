"""Shared Groq JSON completion for agent runners (no FastAPI)."""

from __future__ import annotations

import logging
from typing import TypeVar

from pydantic import BaseModel

from nutrios.core.config.settings import Settings
from nutrios.services.groq_client import create_groq_client

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class AgentGroqError(Exception):
    """Raised when Groq returns nothing usable for a structured agent step."""


def complete_agent_json(
    settings: Settings,
    *,
    system_prompt: str,
    user_message: str,
    response_model: type[T],
    temperature: float = 0.55,
) -> T:
    """Call Groq with JSON mode and validate into ``response_model``."""
    client = create_groq_client(settings)
    if client is None:
        raise AgentGroqError("Groq client is not configured")

    try:
        completion = client.chat.completions.create(
            model=settings.groq_model,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Groq agent call failed")
        raise AgentGroqError("LLM provider request failed") from exc

    choice = completion.choices[0].message.content
    if not choice:
        raise AgentGroqError("LLM returned an empty response")

    try:
        return response_model.model_validate_json(choice)
    except Exception as exc:
        logger.exception("Failed to parse agent JSON into %s", response_model.__name__)
        raise AgentGroqError("LLM response was not valid structured JSON") from exc
