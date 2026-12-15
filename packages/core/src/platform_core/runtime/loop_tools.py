"""Tool definitions in the shape chat models take."""

from typing import Any


def function(name: str, description: str, schema: dict[str, Any]) -> dict[str, Any]:
    return {"type": "function", "function": dict(name=name, description=description, parameters=schema)}
