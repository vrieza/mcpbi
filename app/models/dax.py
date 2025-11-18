"""Schemas for DAX and query-focused endpoints."""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, Field


class DaxQueryRequest(BaseModel):
    query: str = Field(..., description="Full DAX query to execute")


class DaxQueryResponse(BaseModel):
    rows: List[dict[str, Any]]
    elapsed_ms: float


class DaxValidationRequest(BaseModel):
    expression: str = Field(..., description="DAX expression to validate")


class DaxValidationResponse(BaseModel):
    is_valid: bool
    elapsed_ms: Optional[float] = None
    preview: Optional[List[dict[str, Any]]] = None
    error: Optional[str] = None


class PerformanceRequest(BaseModel):
    query: str


class PerformanceResponse(BaseModel):
    status: str
    elapsed_ms: float
    result_sample: Optional[List[dict[str, Any]]] = None
    error: Optional[str] = None
