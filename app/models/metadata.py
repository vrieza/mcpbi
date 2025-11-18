"""Pydantic schemas describing metadata responses."""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, Field


class TableMetadata(BaseModel):
    id: int = Field(..., alias="ID")
    name: str = Field(..., alias="NAME")
    is_visible: Optional[bool] = Field(None, alias="IS_VISIBLE")
    table_type: Optional[str] = Field(None, alias="TABLE_TYPE")
    row_count: Optional[int] = Field(None, alias="ROW_COUNT")

    class Config:
        populate_by_name = True


class ColumnMetadata(BaseModel):
    name: str = Field(..., alias="NAME")
    data_type: Optional[str] = Field(None, alias="DATA_TYPE")
    is_visible: Optional[bool] = Field(None, alias="IS_VISIBLE")
    format_string: Optional[str] = Field(None, alias="FORMAT_STRING")

    class Config:
        populate_by_name = True


class RelationshipMetadata(BaseModel):
    name: Optional[str] = Field(None, alias="NAME")
    from_table_id: Optional[int] = Field(None, alias="FROM_TABLE_ID")
    from_column_id: Optional[int] = Field(None, alias="FROM_COLUMN_ID")
    to_table_id: Optional[int] = Field(None, alias="TO_TABLE_ID")
    to_column_id: Optional[int] = Field(None, alias="TO_COLUMN_ID")
    is_active: Optional[bool] = Field(None, alias="IS_ACTIVE")

    class Config:
        populate_by_name = True


class MeasureMetadata(BaseModel):
    name: str = Field(..., alias="NAME")
    table_name: Optional[str] = Field(None, alias="TABLE_NAME")
    expression: Optional[str] = Field(None, alias="EXPRESSION")

    class Config:
        populate_by_name = True


class TablePreviewRequest(BaseModel):
    table_name: str
    top_n: int = Field(default=10, gt=0, le=1000)


class TablePreviewResponse(BaseModel):
    rows: List[dict[str, Any]]
