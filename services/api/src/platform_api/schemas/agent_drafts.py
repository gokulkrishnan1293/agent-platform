"""Request and response models for an agent's draft and publishing (docs/12-api.md#registry)."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


class ProblemOut(BaseModel):
    severity: Literal["error", "warning"]
    code: str
    message: str
    step: str | None
    field: str | None


class RefOptionOut(BaseModel):
    ref: str
    type: str | None


class ValidationOut(BaseModel):
    problems: list[ProblemOut]
    references: dict[str, list[RefOptionOut]]
    """Per step id: references its inputs may use, with their types."""
    outputs: list[RefOptionOut]


class DraftOut(BaseModel):
    agent: str
    definition: dict[str, Any]
    definition_hash: str
    updated_by: str
    updated_at: datetime
    validation: ValidationOut


class DraftIn(BaseModel):
    definition: dict[str, Any]


class FromVersionIn(BaseModel):
    version: str


class ChangesOut(BaseModel):
    base_version: str | None
    proposed_version: str
    breaking: list[str]
    steps_added: list[str]
    steps_removed: list[str]
    skills: list[str]
    tools_added: list[str]
    tools_removed: list[str]
    model: str | None
    blocking: list[ProblemOut]
    """What stops publishing at the proposed version; empty when it can go ahead."""
    model_check: str
    gate: dict[str, Any]
    """The draft's gate check (GET /agents/{name}/gate)."""


class PublishIn(BaseModel):
    version: str
    note: str | None = None
    ungated: bool = False
    """Required when the agent has no eval gate: publishing ungated is confirmed, and recorded."""
