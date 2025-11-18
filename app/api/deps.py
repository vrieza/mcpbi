"""Dependency wiring for FastAPI endpoints."""

from fastapi import Request

from ..services.tabular import TabularService


def get_tabular_service(request: Request) -> TabularService:
    service: TabularService | None = getattr(request.app.state, "tabular_service", None)
    if service is None:  # pragma: no cover - indicates startup bug
        raise RuntimeError("Tabular service has not been initialized")
    return service
