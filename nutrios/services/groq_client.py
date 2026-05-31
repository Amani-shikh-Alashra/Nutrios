"""Thin Groq client factory (timeouts, no secrets in code)."""

from groq import Groq

from nutrios.core.config.settings import Settings


def create_groq_client(settings: Settings) -> Groq | None:
    """Return a configured client, or None when no API key is available."""
    if settings.groq_api_key is None:
        return None
    kwargs: dict[str, object] = {
        "api_key": settings.groq_api_key.get_secret_value(),
        "timeout": settings.groq_timeout_seconds,
        "max_retries": 0,
    }
    if settings.groq_base_url:
        kwargs["base_url"] = settings.groq_base_url
    return Groq(**kwargs)
