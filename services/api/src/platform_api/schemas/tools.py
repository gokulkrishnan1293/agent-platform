"""Request and response models for /tools (docs/12-api.md#registry)."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ToolMetricsOut(BaseModel):
    calls_7d: int
    p50_ms: float | None
    error_rate: float | None
    degraded: bool


class CatalogItem(BaseModel):
    name: str
    description: str
    latest_version: str
    versions: list[str]
    tags: list[str]
    side_effects: str
    status: str
    code_changed: bool
    agents_using: int
    metrics: ToolMetricsOut


class ToolVersionOut(BaseModel):
    version: str
    description: str
    tags: list[str]
    side_effects: str
    status: str
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    code_hash: str
    code_changed_at: datetime | None
    synced_at: datetime
    agents_using: list[str]


class RecentCallOut(BaseModel):
    run_id: str
    mode: str
    version: str
    status: str
    ts: datetime
    duration_ms: int | None
    error: str | None


class ToolDetail(BaseModel):
    name: str
    versions: list[ToolVersionOut]
    recent_calls: list[RecentCallOut]


class TryRequest(BaseModel):
    input: dict[str, Any]


class TryResponse(BaseModel):
    run_id: str
    status: str
    output: dict[str, Any] | None
    error: dict[str, Any] | None
    duration_ms: int
