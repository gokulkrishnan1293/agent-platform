"""A tool as the registry holds it: the function, its pydantic models and its catalog fields."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel

from platform_core.definitions.tools import ToolDefinition


@dataclass(frozen=True)
class RegisteredTool:
    name: str
    version: str
    description: str
    fn: Callable[..., Any]
    input_model: type[BaseModel]
    output_model: type[BaseModel]
    code_hash: str
    is_async: bool
    tags: tuple[str, ...] = ()
    side_effects: Literal["none", "external"] = "none"
    deprecated: bool = False
    timeout_s: float = 30.0

    @property
    def key(self) -> str:
        return f"{self.name}@{self.version}"

    @property
    def major(self) -> str:
        return self.version.split(".")[0]

    def definition(self) -> ToolDefinition:
        """The contract row sync writes to `tools` (without synced_at, which the database sets)."""
        return ToolDefinition(
            name=self.name,
            version=self.version,
            description=self.description,
            tags=list(self.tags),
            side_effects=self.side_effects,
            input_schema=self.input_model.model_json_schema(),
            output_schema=self.output_model.model_json_schema(),
            code_hash=self.code_hash,
            status="deprecated" if self.deprecated else "active",
        )
