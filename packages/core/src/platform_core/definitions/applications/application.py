"""An application definition: a draft or a published version (application-definition.schema.json)."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.applications.workflow_steps import WorkflowStep
from platform_core.definitions.common import Contract, JsonSchema, Reference, Semver, Slug

WorkflowOutput = Reference | Annotated[dict[str, Reference], Field(min_length=1)]
"""One reference, or an object of references that joins several steps' outputs."""


class ApplicationLimits(Contract):
    timeout_s: Annotated[float, Field(ge=1)] | None = None


class ApplicationDefinition(Contract):
    name: Slug
    version: Semver | Literal["draft"]
    description: Annotated[str, Field(max_length=500)] | None = None
    input_schema: JsonSchema
    output_schema: JsonSchema
    steps: Annotated[list[WorkflowStep], Field(min_length=1)]
    output: WorkflowOutput | None = None
    """Default: the output of the only step no other step runs after."""
    limits: ApplicationLimits | None = None
