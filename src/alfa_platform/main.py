from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from loguru import logger
from starlette.exceptions import HTTPException as StarletteHTTPException

from alfa_platform.api.router import api_router
from alfa_platform.core.config import Settings, get_settings
from alfa_platform.core.exceptions.base import AppException
from alfa_platform.core.exceptions.handlers import (
    app_exception_handler,
    http_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from alfa_platform.core.logging import setup_logging
from alfa_platform.infrastructure.database.session import Database


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure FastAPI application."""

    settings = settings or get_settings()

    setup_logging(settings)

    logger.info(
        "Starting application in {} mode",
        settings.app_env,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        database = Database(settings)
        app.state.database = database

        logger.info("Database engine initialized")

        try:
            yield
        finally:
            await database.dispose()
            logger.info("Database engine disposed")

    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        lifespan=lifespan,
    )

    app.state.settings = settings

    app.add_exception_handler(
        AppException,
        app_exception_handler,
    )
    app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )
    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )
    app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )

    app.include_router(api_router)

    return app


app = create_app()
