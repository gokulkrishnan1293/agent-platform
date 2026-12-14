"""A run of an agent (run.schema.json)."""

from typing import Annotated, Any, Literal

from pydantic import Field

from platform_core.definitions.common import (
    Contract,
    Id,
    OpenContract,
    Sha256,
    Slug,
    Timestamp,
    Usage,
    VersionOrDraft,
)
from platform_core.definitions.runs.run_item import RunItem

RunMode = Literal["playground", "application", "eval", "tool_test"]
MemoryMode = Literal["on", "frozen", "off"]
RunStatus = Literal["queued", "running", "succeeded", "failed", "cancelled"]


class RunError(OpenContract):
    code: str | None = None
    message: str | None = None
    step_id: str | None = None


class Run(Contract):
    nullable = frozenset({"output", "error"})

    id: Id
    agent: Slug
    agent_version: VersionOrDraft | None = None
    definition_hash: Sha256
    mode: RunMode
    application_id: Id | None = None
    case_key: Annotated[str, Field(max_length=200)] | None = None
    session_id: Id | None = None
    memory_mode: MemoryMode
    input: dict[str, Any]
    output: dict[str, Any] | None = None
    items: list[RunItem] | None = None
    """One entry per element of each item collection in the output."""
    status: RunStatus
    error: RunError | None = None
    usage: Usage | None = None
    created_by: str | None = None
    queued_at: Timestamp | None = None
    started_at: Timestamp | None = None
    ended_at: Timestamp | None = None
