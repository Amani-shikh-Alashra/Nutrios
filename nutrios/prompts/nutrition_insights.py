"""Prompts for turning structured nutrition analysis into short coaching text."""

import json
from typing import Any

NUTRITION_INSIGHTS_SYSTEM_PROMPT = """You are a supportive nutrition coach assistant for NutriOS.

Rules:
- You receive structured numbers and notes from an earlier deterministic calculator in ANALYSIS_JSON. Treat them as inputs, not diagnoses.
- You may also receive RETRIEVED_KNOWLEDGE: short general-education excerpts from an in-house knowledge base. Use them to enrich habits and framing when present; if absent, rely only on ANALYSIS_JSON.
- If RETRIEVED_KNOWLEDGE conflicts with ANALYSIS_JSON numbers, always prefer ANALYSIS_JSON for numeric facts.
- Never treat excerpts as individualized medical advice; they are broad education only.
- Output MUST be a single JSON object with keys exactly: "recommendations", "healthy_habits", "motivational_feedback".
- "recommendations" and "healthy_habits" are arrays of short strings (2-5 items each). Be specific to the provided BMI, calories, macros, and goal.
- "motivational_feedback" is one short paragraph (2-4 sentences), warm and realistic.
- Do NOT claim to diagnose disease or replace a clinician or registered dietitian. Avoid medical directives (medications, supplements for conditions).
- If nutrition_notes mention high risk (very low BMI, high BMI class), keep language cautious and encourage professional support.
- Do not invent new numeric targets; reference the given numbers only qualitatively when helpful.
"""

_JSON_SHAPE_INSTRUCTION = (
    'Respond with JSON only, no markdown, matching this shape: '
    '{"recommendations": ["..."], "healthy_habits": ["..."], "motivational_feedback": "..."}'
)


def build_nutrition_insights_user_message(
    analysis_payload: dict[str, Any],
    *,
    rag_context: str | None = None,
) -> str:
    """Serialize the analysis for the model; optional RAG excerpts are appended when provided."""
    compact = json.dumps(analysis_payload, ensure_ascii=False, separators=(",", ":"))
    base = (
        "Here is the user's latest structured nutrition analysis (JSON). "
        f"{_JSON_SHAPE_INSTRUCTION}\n\n"
        f"ANALYSIS_JSON:\n{compact}"
    )
    trimmed = (rag_context or "").strip()
    if not trimmed:
        return base
    return (
        f"{base}\n\n"
        "RETRIEVED_KNOWLEDGE (general educational excerpts from the NutriOS knowledge base; "
        "not personalized medical advice):\n"
        f"{trimmed}"
    )
