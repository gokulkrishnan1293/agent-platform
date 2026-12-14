"""Response model for GET /health."""

from typing import Literal

from pydantic import BaseModel


class DatabaseStatus(BaseModel):
    ok: bool
    server_version: str | None = None
    pgvector_version: str | None = None
    migration: str | None = None
    error: str | None = None


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: DatabaseStatus
