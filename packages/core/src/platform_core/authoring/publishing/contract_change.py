"""Breaking contract changes between two versions, top-level fields only.

Input is breaking when a caller's old payload may no longer be accepted: a new required field, a removed
field, or a changed type. Output is breaking when a consumer may no longer find what it read: a removed
field, a field no longer required, or a changed type.
"""

from typing import Any, Literal

from platform_core.authoring.validation import SchemaView

Side = Literal["input", "output"]


def breaking_changes(old: dict[str, Any], new: dict[str, Any], side: Side) -> list[str]:
    before, after = _fields(old), _fields(new)
    old_required, new_required = _required(old), _required(new)
    changes = [f"{side} field {name} removed" for name in sorted(before.keys() - after.keys())]
    for name in sorted(before.keys() & after.keys()):
        was, now = before[name].types(), after[name].types()
        if was is not None and now is not None and was != now:
            changes.append(f"{side} field {name} changed type")
    if side == "input":
        changes += [f"input field {n} is now required" for n in sorted(new_required - old_required)]
    else:
        gone = (old_required - new_required) & after.keys()
        changes += [f"output field {n} is no longer always present" for n in sorted(gone)]
    return changes


def _fields(schema: dict[str, Any]) -> dict[str, SchemaView]:
    view = SchemaView.of(schema)
    names = view.resolved().schema.get("properties") or {}
    return {name: field for name in names if (field := view.field(name)) is not None}


def _required(schema: dict[str, Any]) -> set[str]:
    return set(SchemaView.of(schema).resolved().schema.get("required") or [])
