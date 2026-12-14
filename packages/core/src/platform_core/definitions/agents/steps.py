"""Steps: a tool step calls one tool; an agent step runs a model loop with a skill and tools."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.common import (
    Contract,
    JsonSchema,
    ModelSettings,
    Reference,
    SkillRef,
    StepId,
    StepLimits,
    ToolRef,
    ValueOrReference,
)


class StepBase(Contract):
    id: StepId
    description: str | None = None
    inputs: dict[str, ValueOrReference] | None = None
    for_each: Reference | None = None
    """Runs the step once per element of the referenced array; `$item` and `$index` refer to it."""
    max_concurrency: Annotated[int, Field(ge=1)] = 4
    on_item_error: Literal["fail", "skip"] = "fail"


class ToolStep(StepBase):
    type: Literal["tool"]
    tool: ToolRef


class AgentStep(StepBase):
    type: Literal["agent"]
    skill: SkillRef
    tools: list[ToolRef] | None = None
    output_schema: JsonSchema
    model: ModelSettings | None = None
    limits: StepLimits | None = None
    receive_memory: bool = True


Step = Annotated[ToolStep | AgentStep, Field(discriminator="type")]
