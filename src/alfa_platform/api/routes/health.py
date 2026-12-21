from fastapi import APIRouter
from pydantic import BaseModel

from alfa_platform.core.config import get_settings

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: str
    app_name: str


@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
)
async def health_check() -> HealthResponse:
    """Return application health status."""

    settings = get_settings()

    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
    )
