"""Tool definitions for repository tests."""

from typing import Any

from platform_core.definitions.tools import ToolDefinition


def definition(name: str, version: str, code: str = "a", **fields: Any) -> ToolDefinition:
    return ToolDefinition(
        name=name,
        version=version,
        description=f"{name} for repository tests.",
        input_schema={"type": "object"},
        output_schema={"type": "object"},
        code_hash=code * 64,
        status=fields.pop("status", "active"),
        **fields,
    )
