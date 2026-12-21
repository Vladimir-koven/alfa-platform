import logging

from fastapi import FastAPI

from alfa_platform.api.router import api_router
from alfa_platform.core.config import Settings, get_settings
from alfa_platform.core.logging import setup_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure FastAPI application."""

    settings = settings or get_settings()

    setup_logging(settings)

    logger = logging.getLogger(__name__)
    logger.info("Starting application in %s mode", settings.app_env)

    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
    )

    app.state.settings = settings
    app.include_router(api_router)

    return app


app = create_app()
