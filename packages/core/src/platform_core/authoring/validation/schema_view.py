"""Reading a JSON Schema the way reference checks need: field by field, following local `$ref`s."""

from dataclasses import dataclass
from typing import Any

Schema = dict[str, Any]
_JSON_TYPES = {bool: "boolean", int: "integer", float: "number", str: "string", list: "array", dict: "object"}


@dataclass(frozen=True)
class SchemaView:
    """A schema inside its root document, so `#/$defs/…` references resolve. `{}` means unknown."""

    schema: Schema
    root: Schema

    @classmethod
    def of(cls, schema: Schema) -> "SchemaView":
        return cls(schema, schema)

    def resolved(self) -> "SchemaView":
        """Follow `$ref` and drop the null branch of `anyOf`/`oneOf: [X, null]`."""
        schema, seen = self.schema, 0
        while isinstance(schema.get("$ref"), str) and seen < 20:
            name = schema["$ref"].rsplit("/", 1)[-1]
            target = self.root.get("$defs", {}).get(name) or self.root.get("definitions", {}).get(name, {})
            schema, seen = {**target, **{k: v for k, v in schema.items() if k != "$ref"}}, seen + 1
        options = schema.get("anyOf") or schema.get("oneOf")
        if isinstance(options, list):
            present = [o for o in options if o.get("type") != "null"]
            if len(present) == 1:
                return SchemaView(present[0], self.root).resolved()
        return SchemaView(schema, self.root)

    def nullable(self) -> bool:
        options = self.schema.get("anyOf") or self.schema.get("oneOf") or []
        return any(o.get("type") == "null" for o in options) or "null" in _as_list(self.schema.get("type"))

    def types(self) -> frozenset[str] | None:
        """The JSON types a value may have, or None when the schema doesn't say."""
        schema = self.resolved().schema
        declared = _as_list(schema.get("type"))
        if not declared:
            if "properties" in schema:
                declared = ["object"]
            elif "items" in schema:
                declared = ["array"]
            elif "const" in schema or "enum" in schema:
                values = [schema["const"]] if "const" in schema else schema["enum"]
                declared = [_JSON_TYPES.get(type(v), "null") for v in values]
        return frozenset(declared) if declared else None

    def field(self, name: str) -> "SchemaView | None":
        """The schema of field `name`; None when the schema says there is no such field."""
        view = self.resolved()
        types = view.types()
        if types is not None and "object" not in types:
            return None
        properties = view.schema.get("properties")
        if properties is None:
            return SchemaView({}, self.root)
        if name in properties:
            return SchemaView(properties[name], self.root)
        extra = view.schema.get("additionalProperties")
        if isinstance(extra, dict):
            return SchemaView(extra, self.root)
        return SchemaView({}, self.root) if extra is True else None

    def items(self) -> "SchemaView | None":
        """The element schema; None when the schema says this is not an array."""
        view = self.resolved()
        types = view.types()
        if types is not None and "array" not in types:
            return None
        return SchemaView(view.schema.get("items", {}), self.root)

    def array_of(self) -> "SchemaView":
        return SchemaView({"type": "array", "items": self.schema}, self.root)


def _as_list(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []
