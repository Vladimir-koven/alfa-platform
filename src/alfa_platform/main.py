from fastapi import FastAPI
from pydantic import BaseModel

from alfa_platform.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)


class HealthResponse(BaseModel):
    status: str
    app_name: str


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
)
async def health_check() -> HealthResponse:
    """Return application health status."""

    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
    )
