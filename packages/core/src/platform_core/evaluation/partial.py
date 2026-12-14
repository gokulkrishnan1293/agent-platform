"""An output schema that accepts partial answers: the same shapes with no `required` or `minItems`."""

from typing import Any

_DROPPED = ("required", "minItems")


def partial_schema(schema: Any) -> Any:
    if isinstance(schema, list):
        return [partial_schema(s) for s in schema]
    if not isinstance(schema, dict):
        return schema
    result = {}
    for key, value in schema.items():
        if key in _DROPPED:
            continue
        if key in ("properties", "$defs", "patternProperties") and isinstance(value, dict):
            result[key] = {name: partial_schema(sub) for name, sub in value.items()}
        else:
            result[key] = partial_schema(value)
    return result
