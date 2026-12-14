"""Whether a referenced value fits where it goes, by JSON type, and how to name a type in the UI."""

from platform_core.authoring.validation.schema_view import SchemaView


def type_label(view: SchemaView) -> str | None:
    """`string`, `integer|null`, `array<object>`…; None when the schema doesn't say."""
    types = view.types()
    if types is None:
        return None
    labels = []
    for name in sorted(types - {"null"}):
        items = view.items() if name == "array" else None
        inner = type_label(items) if items is not None else None
        labels.append(f"array<{inner}>" if inner else name)
    if "null" in types or view.nullable():
        labels.append("null")
    return "|".join(labels) or None


def misfit(source: SchemaView, target: SchemaView) -> str | None:
    """None when a value described by `source` fits `target`, else the reason.

    Unknown types fit anything. Null is not checked: optional fields are common and the runtime validates
    every value again before a tool runs.
    """
    have, want = source.types(), target.types()
    if have is None or want is None:
        return None
    accepted = want | ({"integer"} if "number" in want else set())
    if (have - {"null"}) and (have - {"null"}) <= accepted:
        return _items_misfit(source, target) if "array" in have and "array" in want else None
    if not have - {"null"}:
        return None
    return f"expects {type_label(target)}, gets {type_label(source)}"


def _items_misfit(source: SchemaView, target: SchemaView) -> str | None:
    have, want = source.items(), target.items()
    if have is None or want is None:
        return None
    reason = misfit(have, want)
    return f"array elements: {reason}" if reason else None
