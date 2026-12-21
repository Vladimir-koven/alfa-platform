import logging
import sys

from loguru import logger

from alfa_platform.core.config import Settings


class InterceptHandler(logging.Handler):
    """Redirect standard logging records to Loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        logger.opt(
            exception=record.exc_info,
            depth=6,
        ).log(level, record.getMessage())


def setup_logging(settings: Settings) -> None:
    """Configure Loguru and intercept standard logging."""

    logger.remove()

    is_production = settings.app_env == "production"

    logger.add(
        sys.stdout,
        level=settings.log_level.upper(),
        format=(
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
            "{level} | {name}:{function}:{line} | {message}"
        ),
        serialize=is_production,
        backtrace=not is_production,
        diagnose=not is_production,
        enqueue=True,
    )

    intercept_handler = InterceptHandler()

    logging.basicConfig(
        handlers=[intercept_handler],
        level=0,
        force=True,
    )

    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        standard_logger = logging.getLogger(logger_name)
        standard_logger.handlers = [intercept_handler]
        standard_logger.propagate = False
