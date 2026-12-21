from fastapi import FastAPI

from alfa_platform.api.router import api_router
from alfa_platform.core.config import get_settings


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""

    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
    )

    app.include_router(api_router)

    return app


app = create_app()
