# MCPBI - FastAPI Tabular MCP Server

This repository now ships a Python/FastAPI implementation of the MCPBI server. The service exposes metadata, DAX execution, and
performance analysis endpoints backed by a Power BI Desktop instance running on the same machine. FastAPI gives us a predictable
project structure, async request handling, and simple dependency injection for the Power BI tabular connection service.

## Project layout

```
app/
├── api/                # FastAPI routers grouped by domain (health, metadata, dax)
├── core/               # Configuration + logging helpers
├── models/             # Pydantic schemas shared by routers
├── services/           # Tabular connection + domain services
└── utils/              # Reusable validation helpers
pyproject.toml          # Python project metadata + dependencies
.env.example            # Sample environment showing required variables
```

## Requirements

- Python 3.10+
- Power BI Desktop with a model open (the server connects to the XMLA endpoint exposed on localhost)
- `pyadomd` dependency (installed automatically when using `pip install -e .`)

## Local setup

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

2. Copy the sample environment file and edit the values to point at your running Power BI Desktop instance:
   ```bash
   cp .env.example .env
   # Update PBI_PORT to match the port reported by Tabular Editor or the Diagnostics CLI
   ```

3. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Open [http://localhost:8000/docs](http://localhost:8000/docs) to interact with the automatically generated OpenAPI
   documentation. The following route groups mirror the tooling that previously shipped with the .NET implementation:

   - `GET /metadata/tables`, `/columns`, `/relationships`, `/measures` for model exploration
   - `POST /dax/query`, `/dax/validate`, `/dax/performance` for execution + diagnostics
   - `POST /metadata/tables/preview` for sampling raw table data

## Production notes

- The server reads configuration from environment variables (`PBI_PORT`, `PBI_DB_ID`, `LOG_LEVEL`, `QUERY_TIMEOUT_SECONDS`). All
  variables support loading from a `.env` file in addition to process environment variables.
- Each request opens a short-lived XMLA/ADOMD connection via `pyadomd`, ensuring that long running DAX queries do not block the
  FastAPI event loop.
- The `TabularService` centralizes queries against DMV tables, so adding custom tools only requires extending that class and
  exposing a router.

## Testing

Use the built-in `dev` extras to install lint/test tools:
```bash
pip install -e .[dev]
pytest
```

Because the Power BI Desktop engine is not available in CI, most tests should mock `TabularService` or run against a static JSON
fixture.
