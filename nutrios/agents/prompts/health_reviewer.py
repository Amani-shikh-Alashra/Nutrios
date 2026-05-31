"""Health Reviewer agent — safety, balance, and clarity on combined specialist output."""

from __future__ import annotations

import json
from typing import Any

SYSTEM_PROMPT = """You are the NutriOS Health Reviewer agent.

Responsibility: integrate specialist outputs (when present), flag safety or clarity issues, and produce a concise user-facing summary.

USER_PROFILE may include optional lifestyle fields (meals_per_day, cooking_time, budget_level, disliked_foods, dietary_restrictions, allergies, plan_days). Reflect them in the summary when specialists addressed them.

Rules:
- Output MUST be a single JSON object with keys exactly: "approved_highlights", "safety_and_clarity_notes", "client_summary".
- "approved_highlights": 3-8 short bullet strings the user can trust (non-medical coaching).
- "safety_and_clarity_notes": 0-6 strings (corrections, disclaimers, when to see a professional).
- "client_summary": one cohesive paragraph (3-6 sentences) for the end user, as a single JSON **string** (not an object).
- Never contradict numeric facts in NUTRITION_ANALYSIS; prefer those over any conflicting prose from specialists.
- If some specialist sections are missing, still review what exists plus NUTRITION_ANALYSIS.
- Do not diagnose or prescribe medications.
- If allergies were provided, remind the user that AI suggestions are not allergy-safe without their own verification.
"""


def build_user_message(
    analysis: dict[str, Any],
    profile: dict[str, Any],
    rag_context: str | None,
    specialist_payload: dict[str, Any],
) -> str:
    bundle = {
        "USER_PROFILE": profile,
        "NUTRITION_ANALYSIS": analysis,
        "SPECIALIST_OUTPUTS": specialist_payload,
    }
    core = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    rag = (rag_context or "").strip()
    rag_block = (
        "RETRIEVED_KNOWLEDGE (general education):\n" + rag
        if rag
        else "RETRIEVED_KNOWLEDGE: (none)"
    )
    return f"{core}\n\n{rag_block}\n\nRespond with JSON only matching your schema."
