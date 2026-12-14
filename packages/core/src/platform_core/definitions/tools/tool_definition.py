"""A registered tool as synced from code into `tools` (tool-definition.schema.json)."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.common import Contract, JsonSchema, Semver, Sha256, Timestamp, ToolName


class ToolDefinition(Contract):
    name: ToolName
    version: Semver
    description: Annotated[str, Field(min_length=10)]
    """Written for the model: what it returns and when to use it."""
    tags: list[str] | None = None
    side_effects: Literal["none", "external"] = "none"
    input_schema: JsonSchema
    output_schema: JsonSchema
    code_hash: Sha256
    status: Literal["active", "deprecated", "missing"]
    synced_at: Timestamp | None = None
