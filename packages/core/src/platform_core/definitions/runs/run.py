"""A run of an agent, of an application's workflow, or of one tool for "Try it" (run.schema.json)."""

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
from platform_core.definitions.runs.run_child import RunChild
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
    nullable = frozenset({"output", "error", "item_index"})

    id: Id
    agent: Slug | None = None
    tool: RunTool | None = None
    """Only on tool_test runs."""
    agent_version: VersionOrDraft | None = None
    definition_hash: Sha256 | None = None
    mode: RunMode
    application_id: Id | None = None
    application_version: Semver | None = None
    parent_run_id: Id | None = None
    """On a child run: the workflow run that started it."""
    parent_step_id: str | None = None
    item_index: int | None = None
    children: list[RunChild] | None = None
    """On a workflow run: its child runs, in step order."""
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
    def _agent_workflow_or_tool(self) -> "Run":
        if self.mode == "tool_test":
            if self.tool is None or self.agent is not None or self.application_version is not None:
                raise ValueError("a tool_test run names a tool, and no agent or application version")
        elif self.tool is not None:
            raise ValueError("only a tool_test run names a tool")
        elif self.agent is None:
            self._check_workflow()
        elif self.definition_hash is None:
            raise ValueError("an agent run names a definition_hash")
        return self

    def _check_workflow(self) -> None:
        """A run with no agent is a workflow run: one application version's workflow for one case."""
        needed = (self.application_id, self.application_version, self.definition_hash, self.case_key)
        if self.mode != "application" or any(value is None for value in needed):
            raise ValueError(
                "a run without an agent is a workflow run: mode application, with application_id, "
                "application_version, definition_hash and case_key"
            )
        if self.parent_run_id is not None:
            raise ValueError("a workflow run has no parent")
