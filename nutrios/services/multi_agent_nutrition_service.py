"""Multi-agent nutrition pipeline: analysis → RAG → specialists → reviewer."""

from __future__ import annotations

import json
import logging
from collections.abc import Iterator
from typing import Any

from nutrios.agents import habit_coach_agent, health_reviewer_agent, meal_planner_agent, nutrition_expert_agent
from nutrios.agents.prompts import habit_coach, health_reviewer, meal_planner, nutrition_expert
from nutrios.core.config.settings import Settings
from nutrios.schemas.agent_analysis import (
    HabitCoachAgentOutput,
    HealthReviewerAgentOutput,
    MealPlannerAgentOutput,
    MultiAgentNutritionResponse,
    NutritionExpertAgentOutput,
)
from nutrios.schemas.nutrition_analysis import AgentAnalysisInput
from nutrios.services.groq_client import create_groq_client
from nutrios.services import nutrition_rag_context, nutrition_service

logger = logging.getLogger(__name__)


def run_multi_agent_nutrition_analysis(
    profile: AgentAnalysisInput,
    settings: Settings,
) -> MultiAgentNutritionResponse:
    """Deterministic core, RAG context, three specialists, then a safety-oriented reviewer."""
    core = nutrition_service.compute_core_analysis(profile)
    base = core.model_dump()

    if settings.groq_api_key is None:
        return MultiAgentNutritionResponse(
            **base,
            pipeline_error="AI agents are unavailable: set GROQ_API_KEY in the environment or .env file.",
        )

    rag_chunks, rag_block = nutrition_rag_context.collect_context_for_nutrition_insights(
        profile, core, settings
    )
    rag_sources, rag_count = nutrition_rag_context.rag_debug_from_chunks(rag_chunks)

    analysis_json = core.model_dump(mode="json")
    profile_json = profile.model_dump(mode="json", exclude_none=True)
    rag_context = rag_block or None

    agent_errors: dict[str, str] = {}

    expert = nutrition_expert_agent.run_safe(
        analysis=analysis_json, profile=profile_json, rag_context=rag_context, settings=settings
    )
    if expert is None:
        agent_errors[nutrition_expert_agent.AGENT_ID] = "Nutrition Expert agent did not return a valid result."

    meal = meal_planner_agent.run_safe(
        analysis=analysis_json, profile=profile_json, rag_context=rag_context, settings=settings
    )
    if meal is None:
        agent_errors[meal_planner_agent.AGENT_ID] = "Meal Planner agent did not return a valid result."

    habit = habit_coach_agent.run_safe(
        analysis=analysis_json, profile=profile_json, rag_context=rag_context, settings=settings
    )
    if habit is None:
        agent_errors[habit_coach_agent.AGENT_ID] = "Habit Coach agent did not return a valid result."

    specialist_payload = {
        "nutrition_expert": expert.model_dump(mode="json") if expert else None,
        "meal_planner": meal.model_dump(mode="json") if meal else None,
        "habit_coach": habit.model_dump(mode="json") if habit else None,
    }

    reviewer = health_reviewer_agent.run_safe(
        analysis=analysis_json,
        profile=profile_json,
        rag_context=rag_context,
        specialist_payload=specialist_payload,
        settings=settings,
    )
    if reviewer is None:
        agent_errors[health_reviewer_agent.AGENT_ID] = "Health Reviewer agent did not return a valid result."

    if agent_errors:
        logger.info("Multi-agent pipeline completed with partial failures: %s", list(agent_errors))

    return MultiAgentNutritionResponse(
        **base,
        rag_retrieved_sources=rag_sources,
        rag_retrieved_chunk_count=rag_count,
        nutrition_expert=expert,
        meal_planner=meal,
        habit_coach=habit,
        health_reviewer=reviewer,
        agent_errors=agent_errors,
        pipeline_error=None,
    )


def _sse(event: str, payload: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, default=str)}\n\n"


def _stream_agent_json(
    *,
    agent_id: str,
    system_prompt: str,
    user_message: str,
    response_model: type,
    temperature: float,
    model_name: str,
    settings: Settings,
) -> Iterator[tuple[str, Any]]:
    client = create_groq_client(settings)
    if client is None:
        yield "error", "Groq client is not configured"
        return

    content = ""
    try:
        stream = client.chat.completions.create(
            model=model_name,
            temperature=temperature,
            max_tokens=600,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                content += delta
                yield "chunk", delta
    except Exception as exc:
        logger.exception("%s streaming call failed", agent_id)
        yield "error", f"LLM provider request failed: {exc}"
        return

    if not content.strip():
        yield "error", "LLM returned an empty response"
        return

    try:
        yield "complete", response_model.model_validate_json(content)
    except Exception as exc:
        logger.exception("Failed to parse streamed %s JSON", agent_id)
        yield "error", f"LLM response was not valid structured JSON: {exc}"


def stream_multi_agent_nutrition_analysis(
    profile: AgentAnalysisInput,
    settings: Settings,
) -> Iterator[str]:
    core = nutrition_service.compute_core_analysis(profile)
    base = core.model_dump()
    yield _sse("status", {"step": "Preparing profile"})

    if settings.groq_api_key is None:
        final = MultiAgentNutritionResponse(
            **base,
            pipeline_error="AI agents are unavailable: set GROQ_API_KEY in the environment or .env file.",
        )
        yield _sse("final", final.model_dump(mode="json"))
        return

    yield _sse("status", {"step": "Core nutrition calculation"})
    rag_chunks, rag_block = nutrition_rag_context.collect_context_for_nutrition_insights(
        profile, core, settings
    )
    rag_sources, rag_count = nutrition_rag_context.rag_debug_from_chunks(rag_chunks)
    analysis_json = core.model_dump(mode="json")
    profile_json = profile.model_dump(mode="json", exclude_none=True)
    rag_context = rag_block or None
    agent_errors: dict[str, str] = {}

    agent_outputs: dict[str, Any] = {
        "nutrition_expert": None,
        "meal_planner": None,
        "habit_coach": None,
        "health_reviewer": None,
    }

    agent_specs = [
        (
            "nutrition_expert",
            "Nutrition Expert",
            nutrition_expert.SYSTEM_PROMPT,
            nutrition_expert.build_user_message(analysis_json, profile_json, rag_context),
            NutritionExpertAgentOutput,
            0.5,
        ),
        (
            "meal_planner",
            "Meal Planner",
            meal_planner.SYSTEM_PROMPT,
            meal_planner.build_user_message(analysis_json, profile_json, rag_context),
            MealPlannerAgentOutput,
            0.55,
        ),
        (
            "habit_coach",
            "Habit Coach",
            habit_coach.SYSTEM_PROMPT,
            habit_coach.build_user_message(analysis_json, profile_json, None),
            HabitCoachAgentOutput,
            0.6,
        ),
    ]

    for agent_id, label, system_prompt, user_message, response_model, temperature in agent_specs:
        yield _sse("agent_status", {"agent": agent_id, "label": label, "status": "Streaming"})
        for event, value in _stream_agent_json(
            agent_id=agent_id,
            system_prompt=system_prompt,
            user_message=user_message,
            response_model=response_model,
            temperature=temperature,
            model_name="llama-3.1-8b-instant",
            settings=settings,
        ):
            if event == "chunk":
                yield _sse("agent_chunk", {"agent": agent_id, "text": value})
            elif event == "complete":
                agent_outputs[agent_id] = value
                yield _sse("agent_complete", {"agent": agent_id, "output": value.model_dump(mode="json")})
            elif event == "error":
                agent_errors[agent_id] = str(value)
                yield _sse("agent_error", {"agent": agent_id, "message": str(value)})

    specialist_payload = {
        "nutrition_expert": agent_outputs["nutrition_expert"].model_dump(mode="json") if agent_outputs["nutrition_expert"] else None,
        "meal_planner": agent_outputs["meal_planner"].model_dump(mode="json") if agent_outputs["meal_planner"] else None,
        "habit_coach": agent_outputs["habit_coach"].model_dump(mode="json") if agent_outputs["habit_coach"] else None,
    }
    reviewer_message = health_reviewer.build_user_message(
        analysis_json,
        profile_json,
        None,
        specialist_payload,
    )
    yield _sse("agent_status", {"agent": "health_reviewer", "label": "Health Reviewer", "status": "Streaming"})
    for event, value in _stream_agent_json(
        agent_id="health_reviewer",
        system_prompt=health_reviewer.SYSTEM_PROMPT,
        user_message=reviewer_message,
        response_model=HealthReviewerAgentOutput,
        temperature=0.35,
        model_name=settings.groq_model,
        settings=settings,
    ):
        if event == "chunk":
            yield _sse("agent_chunk", {"agent": "health_reviewer", "text": value})
        elif event == "complete":
            agent_outputs["health_reviewer"] = value
            yield _sse("agent_complete", {"agent": "health_reviewer", "output": value.model_dump(mode="json")})
        elif event == "error":
            agent_errors["health_reviewer"] = str(value)
            yield _sse("agent_error", {"agent": "health_reviewer", "message": str(value)})

    final = MultiAgentNutritionResponse(
        **base,
        rag_retrieved_sources=rag_sources,
        rag_retrieved_chunk_count=rag_count,
        nutrition_expert=agent_outputs["nutrition_expert"],
        meal_planner=agent_outputs["meal_planner"],
        habit_coach=agent_outputs["habit_coach"],
        health_reviewer=agent_outputs["health_reviewer"],
        agent_errors=agent_errors,
        pipeline_error=None,
    )
    yield _sse("final", final.model_dump(mode="json"))
