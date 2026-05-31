"""Shared context serialization for agent user messages (no I/O)."""

from __future__ import annotations

import json
from typing import Any


def analysis_and_profile_json(analysis: dict[str, Any], profile: dict[str, Any]) -> str:
    """Compact JSON for prompts."""
    bundle = {"USER_PROFILE": profile, "NUTRITION_ANALYSIS": analysis}
    return json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))


def rag_section(rag_context: str | None) -> str:
    """Return a labeled RAG block or an explicit empty marker."""
    text = (rag_context or "").strip()
    if not text:
        return "RETRIEVED_KNOWLEDGE: (none — rely on analysis only)"
    return "RETRIEVED_KNOWLEDGE (general education, not medical advice):\n" + text
