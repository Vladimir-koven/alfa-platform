from fastapi import APIRouter, Request
from loguru import logger
from pydantic import BaseModel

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
async def health_check(request: Request) -> HealthResponse:
    """Return application health status."""

    logger.info("Health check requested")

    settings = request.app.state.settings

    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
    )
