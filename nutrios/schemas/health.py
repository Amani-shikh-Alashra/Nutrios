"""Response models for health checks."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Simple liveness payload for probes and manual checks."""

    status: str = Field(description="Service state, e.g. ok")
    service: str = Field(description="Logical service name")
