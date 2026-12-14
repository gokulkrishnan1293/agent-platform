"""Workflow steps: an agent step runs a pinned agent version as a child run; a tool step calls one tool."""

from typing import Annotated, Literal

from pydantic import Field, field_validator

from platform_core.definitions.applications.agent_ref import AgentRef
from platform_core.definitions.common import Contract, Reference, StepId, ToolRef, ValueOrReference
from platform_core.definitions.feedback import FeedbackPolicy


class WorkflowStepBase(Contract):
    id: StepId
    description: str | None = None
    after: list[StepId] | None = None
    """Steps this one waits for. None: the previous step. Empty: starts with the run."""
    inputs: dict[str, ValueOrReference] | None = None
    for_each: Reference | None = None
    max_concurrency: Annotated[int, Field(ge=1)] = 4
    on_item_error: Literal["fail", "skip"] = "fail"

    @field_validator("after")
    @classmethod
    def _unique(cls, after: list[str] | None) -> list[str] | None:
        if after is not None and len(set(after)) != len(after):
            raise ValueError("after lists a step twice")
        return after


class WorkflowAgentStep(WorkflowStepBase):
    type: Literal["agent"]
    agent: AgentRef
    memory_mode: Literal["on", "off"] = "on"
    feedback_policy: FeedbackPolicy | None = None
    """None keeps the agent-level comparison settings and a 30-day window."""


class WorkflowToolStep(WorkflowStepBase):
    type: Literal["tool"]
    tool: ToolRef


WorkflowStep = Annotated[WorkflowAgentStep | WorkflowToolStep, Field(discriminator="type")]
