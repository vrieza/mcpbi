"""DAX execution and diagnostics endpoints."""

from fastapi import APIRouter, Depends

from ...models.dax import (
    DaxQueryRequest,
    DaxQueryResponse,
    DaxValidationRequest,
    DaxValidationResponse,
    PerformanceRequest,
    PerformanceResponse,
)
from ...services.tabular import TabularService
from ..deps import get_tabular_service

router = APIRouter(prefix="/dax", tags=["dax"])


@router.post("/query", response_model=DaxQueryResponse)
async def run_query(payload: DaxQueryRequest, tabular: TabularService = Depends(get_tabular_service)):
    result = await tabular.run_dax(payload.query)
    return DaxQueryResponse(rows=result.rows, elapsed_ms=result.elapsed_ms)


@router.post("/validate", response_model=DaxValidationResponse)
async def validate(payload: DaxValidationRequest, tabular: TabularService = Depends(get_tabular_service)):
    return await tabular.validate_dax(payload.expression)


@router.post("/performance", response_model=PerformanceResponse)
async def analyze_performance(payload: PerformanceRequest, tabular: TabularService = Depends(get_tabular_service)):
    return await tabular.analyze_performance(payload.query)
