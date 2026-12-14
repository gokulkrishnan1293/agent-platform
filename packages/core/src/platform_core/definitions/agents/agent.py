"""An agent definition: a draft or a published version (agent-definition.schema.json)."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.agents.eval_gate import EvalGate
from platform_core.definitions.agents.memory_policy import MemoryPolicy
from platform_core.definitions.agents.output_schema import OutputSchema
from platform_core.definitions.agents.steps import Step
from platform_core.definitions.common import Contract, JsonSchema, ModelSettings, Reference, Semver, Slug


class AgentLimits(Contract):
    max_tokens: Annotated[int, Field(ge=1)] | None = None
    timeout_s: Annotated[float, Field(ge=1)] | None = None


class AgentDefinition(Contract):
    name: Slug
    version: Semver | Literal["draft"]
    description: Annotated[str, Field(max_length=500)] | None = None
    input_schema: JsonSchema
    output_schema: OutputSchema
    model: ModelSettings
    steps: Annotated[list[Step], Field(min_length=1)]
    output: Reference | None = None
    """What becomes the run output. Default: the last step's output."""
    memory: MemoryPolicy | None = None
    limits: AgentLimits | None = None
    eval_gate: EvalGate | None = None
