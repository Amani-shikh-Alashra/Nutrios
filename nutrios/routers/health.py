"""Liveness-style endpoint (often used by load balancers and ops)."""

from fastapi import APIRouter

from nutrios.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return a minimal OK payload if the process is running."""
    return HealthResponse(status="ok", service="nutrios-api")
