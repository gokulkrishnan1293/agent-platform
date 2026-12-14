"""A run of an agent, or of one tool for "Try it" (run.schema.json)."""

from typing import Annotated, Any, Literal

from pydantic import Field, model_validator

from platform_core.definitions.common import (
    Contract,
    Id,
    OpenContract,
    Semver,
    Sha256,
    Slug,
    Timestamp,
    ToolName,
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


class RunTool(Contract):
    """The tool a `tool_test` run called, at its exact version."""

    name: ToolName
    version: Semver


class Run(Contract):
    nullable = frozenset({"output", "error"})

    id: Id
    agent: Slug | None = None
    tool: RunTool | None = None
    """Only on tool_test runs."""
    agent_version: VersionOrDraft | None = None
    definition_hash: Sha256 | None = None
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

    @model_validator(mode="after")
    def _agent_or_tool(self) -> "Run":
        if self.mode == "tool_test":
            if self.tool is None or self.agent is not None:
                raise ValueError("a tool_test run names a tool and no agent")
        elif self.agent is None or self.definition_hash is None or self.tool is not None:
            raise ValueError("an agent run names an agent and a definition_hash, and no tool")
        return self
