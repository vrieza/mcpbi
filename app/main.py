"""FastAPI entrypoint for the Python implementation of MCPBI."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.routes import dax, health, metadata
from .core.config import get_settings
from .core.logging import configure_logging
from .services.tabular import TabularService


@asynccontextmanager
def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings)
    tabular_service = TabularService(settings)
    app.state.tabular_service = tabular_service
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    application.include_router(health.router)
    application.include_router(metadata.router)
    application.include_router(dax.router)
    return application


app = create_app()
