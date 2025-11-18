"""Application configuration helpers."""
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central application configuration loaded from environment variables."""

    app_name: str = Field(default="MCPBI", description="Human readable service name")
    environment: Literal["local", "dev", "test", "prod"] = Field(
        default="local",
        validation_alias="ENVIRONMENT",
        description="Runtime environment tag",
    )
    pbi_port: int = Field(..., validation_alias="PBI_PORT", description="Power BI Desktop port")
    pbi_db_id: str = Field(..., validation_alias="PBI_DB_ID", description="Tabular model catalog name")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    query_timeout_seconds: int = Field(default=60, validation_alias="QUERY_TIMEOUT_SECONDS")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


@lru_cache
def get_settings() -> Settings:
    """Return a cached ``Settings`` instance so it is only parsed once."""

    return Settings()
