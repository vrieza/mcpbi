"""Service layer responsible for querying the Tabular model via ADOMD."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Sequence

from ..core.config import Settings
from ..utils.validation import validate_identifier

LOGGER = logging.getLogger("app.services.tabular")


@dataclass(slots=True)
class QueryResult:
    """Simple container describing the outcome of a query execution."""

    rows: List[Dict[str, Any]]
    elapsed_ms: float


class TabularService:
    """Thin wrapper around Pyadomd that exposes higher level helpers."""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._connection_string = self._build_connection_string(settings)
        self._timeout = settings.query_timeout_seconds
        LOGGER.debug("Tabular service initialized", extra={"port": settings.pbi_port, "db": settings.pbi_db_id})

    @staticmethod
    def _build_connection_string(settings: Settings) -> str:
        return f"Provider=MSOLAP;Data Source=localhost:{settings.pbi_port};Initial Catalog={settings.pbi_db_id};"

    @staticmethod
    def _quote(value: str) -> str:
        """Escape single quotes for DMV filters."""

        return value.replace("'", "''")

    async def _execute(self, query: str) -> QueryResult:
        LOGGER.debug("Executing query", extra={"query": query})

        def _run() -> QueryResult:
            start = time.perf_counter()
            try:
                from pyadomd import Pyadomd  # type: ignore
            except ModuleNotFoundError as exc:  # pragma: no cover - exercised at runtime only
                raise RuntimeError(
                    "pyadomd is not installed. Install optional dependencies to connect to Power BI Desktop."
                ) from exc

            with Pyadomd(self._connection_string, timeout=self._timeout) as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                columns: Sequence[str] = [col[0] for col in cursor.description]
                rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                cursor.close()
            elapsed_ms = (time.perf_counter() - start) * 1000
            return QueryResult(rows=rows, elapsed_ms=elapsed_ms)

        return await asyncio.to_thread(_run)

    async def run_dax(self, query: str) -> QueryResult:
        if not query:
            raise ValueError("DAX query cannot be empty")
        return await self._execute(query)

    async def list_tables(self) -> List[Dict[str, Any]]:
        query = """
        SELECT [ID], [NAME], [IS_VISIBLE], [TABLE_TYPE], [LINEAGE_TAG], [ROW_COUNT]
        FROM $SYSTEM.TMSCHEMA_TABLES
        ORDER BY [NAME]
        """
        return (await self._execute(query)).rows

    async def get_table_details(self, table_name: str) -> Dict[str, Any] | None:
        safe_name = validate_identifier(table_name)
        quoted = self._quote(safe_name)
        query = f"""
        SELECT TOP 1 *
        FROM $SYSTEM.TMSCHEMA_TABLES
        WHERE [NAME] = '{quoted}'
        """
        rows = (await self._execute(query)).rows
        return rows[0] if rows else None

    async def get_table_columns(self, table_name: str) -> List[Dict[str, Any]]:
        safe_name = validate_identifier(table_name)
        quoted = self._quote(safe_name)
        query = f"""
        SELECT c.[NAME], c.[DATA_TYPE], c.[IS_VISIBLE], c.[FORMAT_STRING]
        FROM $SYSTEM.TMSCHEMA_COLUMNS c
        INNER JOIN $SYSTEM.TMSCHEMA_TABLES t ON c.[TABLE_ID] = t.[ID]
        WHERE t.[NAME] = '{quoted}'
        ORDER BY c.[ORDINAL]
        """
        return (await self._execute(query)).rows

    async def get_table_relationships(self, table_name: str) -> List[Dict[str, Any]]:
        safe_name = validate_identifier(table_name)
        quoted = self._quote(safe_name)
        query = f"""
        SELECT r.[NAME], r.[FROM_TABLE_ID], r.[FROM_COLUMN_ID], r.[TO_TABLE_ID], r.[TO_COLUMN_ID], r.[IS_ACTIVE]
        FROM $SYSTEM.TMSCHEMA_RELATIONSHIPS r
        INNER JOIN $SYSTEM.TMSCHEMA_TABLES t ON t.[ID] = r.[TO_TABLE_ID] OR t.[ID] = r.[FROM_TABLE_ID]
        WHERE t.[NAME] = '{quoted}'
        """
        return (await self._execute(query)).rows

    async def list_measures(self, table_name: str | None = None) -> List[Dict[str, Any]]:
        filter_clause = ""
        if table_name:
            safe_name = validate_identifier(table_name)
            filter_clause = f"WHERE t.[NAME] = '{self._quote(safe_name)}'"
        query = f"""
        SELECT m.[NAME], t.[NAME] AS [TABLE_NAME], m.[IS_VISIBLE]
        FROM $SYSTEM.TMSCHEMA_MEASURES m
        INNER JOIN $SYSTEM.TMSCHEMA_TABLES t ON m.[TABLE_ID] = t.[ID]
        {filter_clause}
        ORDER BY t.[NAME], m.[NAME]
        """
        return (await self._execute(query)).rows

    async def get_measure_details(self, measure_name: str) -> Dict[str, Any] | None:
        safe_name = validate_identifier(measure_name)
        quoted = self._quote(safe_name)
        query = f"""
        SELECT TOP 1 m.*, t.[NAME] AS [TABLE_NAME]
        FROM $SYSTEM.TMSCHEMA_MEASURES m
        INNER JOIN $SYSTEM.TMSCHEMA_TABLES t ON m.[TABLE_ID] = t.[ID]
        WHERE m.[NAME] = '{quoted}'
        """
        rows = (await self._execute(query)).rows
        return rows[0] if rows else None

    async def preview_table_data(self, table_name: str, top_n: int = 10) -> List[Dict[str, Any]]:
        if top_n <= 0 or top_n > 1000:
            raise ValueError("top_n must be between 1 and 1000")
        safe_name = validate_identifier(table_name)
        query = f"EVALUATE TOPN({top_n}, '{self._quote(safe_name)}')"
        return (await self._execute(query)).rows

    async def validate_dax(self, expression: str) -> Dict[str, Any]:
        if not expression:
            raise ValueError("DAX expression is required")
        try:
            result = await self._execute(f"EVALUATE ROW(\"Result\", {expression})")
            return {"is_valid": True, "elapsed_ms": result.elapsed_ms, "preview": result.rows[:1]}
        except Exception as exc:  # pragma: no cover - relies on external engine
            LOGGER.exception("Validation failed")
            return {"is_valid": False, "error": str(exc)}

    async def analyze_performance(self, query: str) -> Dict[str, Any]:
        start = time.perf_counter()
        try:
            rows = (await self.run_dax(query)).rows
            elapsed_ms = (time.perf_counter() - start) * 1000
            return {
                "status": "completed",
                "elapsed_ms": elapsed_ms,
                "result_sample": rows[:1],
            }
        except Exception as exc:  # pragma: no cover
            elapsed_ms = (time.perf_counter() - start) * 1000
            return {
                "status": "failed",
                "elapsed_ms": elapsed_ms,
                "error": str(exc),
            }
