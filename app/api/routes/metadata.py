"""Metadata endpoints exposing DMV backed insights."""

from fastapi import APIRouter, Depends, HTTPException

from ...models.metadata import (
    ColumnMetadata,
    MeasureMetadata,
    RelationshipMetadata,
    TableMetadata,
    TablePreviewRequest,
    TablePreviewResponse,
)
from ...services.tabular import TabularService
from ..deps import get_tabular_service

router = APIRouter(prefix="/metadata", tags=["metadata"])


@router.get("/tables", response_model=list[TableMetadata])
async def list_tables(tabular: TabularService = Depends(get_tabular_service)):
    return await tabular.list_tables()


@router.get("/tables/{table_name}", response_model=TableMetadata)
async def table_details(table_name: str, tabular: TabularService = Depends(get_tabular_service)):
    table = await tabular.get_table_details(table_name)
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")
    return table


@router.get("/tables/{table_name}/columns", response_model=list[ColumnMetadata])
async def table_columns(table_name: str, tabular: TabularService = Depends(get_tabular_service)):
    return await tabular.get_table_columns(table_name)


@router.get("/tables/{table_name}/relationships", response_model=list[RelationshipMetadata])
async def table_relationships(table_name: str, tabular: TabularService = Depends(get_tabular_service)):
    return await tabular.get_table_relationships(table_name)


@router.get("/measures", response_model=list[MeasureMetadata])
async def list_measures(table: str | None = None, tabular: TabularService = Depends(get_tabular_service)):
    return await tabular.list_measures(table)


@router.get("/measures/{measure_name}", response_model=MeasureMetadata)
async def measure_details(measure_name: str, tabular: TabularService = Depends(get_tabular_service)):
    measure = await tabular.get_measure_details(measure_name)
    if not measure:
        raise HTTPException(status_code=404, detail="Measure not found")
    return measure


@router.post("/tables/preview", response_model=TablePreviewResponse)
async def preview_table(
    request: TablePreviewRequest,
    tabular: TabularService = Depends(get_tabular_service),
):
    rows = await tabular.preview_table_data(request.table_name, request.top_n)
    return TablePreviewResponse(rows=rows)
