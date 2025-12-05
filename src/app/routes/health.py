"""Health check and version routes."""

from fastapi import APIRouter

from src.app import __version__
from src.app.config import get_settings
from src.app.models import HealthStatus
from src.app.services.coingecko import coingecko_service

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthStatus,
    summary="Health check",
    description="Check the health status of the API and its dependencies.",
    responses={
        200: {"description": "Health status of the API"},
    },
)
async def health_check() -> HealthStatus:
    """Check health of the API and dependent services."""
    settings = get_settings()

    coingecko_healthy = await coingecko_service.check_health()

    services = {
        "coingecko": {
            "status": "healthy" if coingecko_healthy else "unhealthy",
            "url": settings.coingecko_base_url,
        },
    }

    overall_status = "healthy" if coingecko_healthy else "degraded"

    return HealthStatus(
        status=overall_status,
        version=__version__,
        services=services,
    )


@router.get(
    "/version",
    summary="Get API version",
    description="Get the current version of the API.",
    responses={
        200: {"description": "API version information"},
    },
)
async def get_version() -> dict:
    """Get API version information."""
    settings = get_settings()

    return {
        "name": settings.app_name,
        "version": __version__,
        "api_version": "v1",
    }
