"""Health check endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    service: str
    version: str


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Check if the service is healthy."""
    return HealthResponse(
        status="healthy",
        service="cloudnote-ai",
        version="0.1.0",
    )


@router.get("/api/v1/health", response_model=HealthResponse)
async def api_health_check() -> HealthResponse:
    """API versioned health check."""
    return HealthResponse(
        status="healthy",
        service="cloudnote-ai",
        version="0.1.0",
    )
