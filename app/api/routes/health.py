"""Health probe endpoints."""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/ready", summary="Readiness probe")
def ready() -> dict[str, str]:
    return {"status": "ok"}
