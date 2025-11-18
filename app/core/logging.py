"""Logging helpers used across the FastAPI application."""

import logging
from logging.config import dictConfig

from .config import Settings


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
        }
    },
    "loggers": {
        "": {"handlers": ["console"], "level": "INFO"},
        "uvicorn.error": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "uvicorn.access": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}


def configure_logging(settings: Settings) -> None:
    """Configure the root logger using the provided settings."""

    config = LOGGING_CONFIG.copy()
    config["loggers"][""]["level"] = settings.log_level.upper()
    dictConfig(config)
    logging.getLogger(__name__).debug("Logging configured", extra={"level": settings.log_level})
