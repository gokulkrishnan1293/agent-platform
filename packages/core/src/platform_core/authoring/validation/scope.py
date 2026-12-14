"""What a step can refer to, and what each reference resolves to (docs/03-agents.md#references)."""

from dataclasses import dataclass, field
from typing import Any

from platform_core.authoring.validation.schema_view import SchemaView
from platform_core.authoring.validation.type_fit import type_label

INDEX = SchemaView.of({"type": "integer", "minimum": 0})
OPTION_DEPTH = 3


@dataclass(frozen=True)
class RefOption:
    """A reference the inspector may offer, with its type for filtering."""

    ref: str
    type: str | None


def is_reference(value: Any) -> bool:
    return isinstance(value, str) and value.startswith("$")


@dataclass
class Scope:
    input: SchemaView
    steps: dict[str, SchemaView] = field(default_factory=dict)
    """Outputs of the steps before this one (a list for a `for_each` step)."""
    later: set[str] = field(default_factory=set)
    """Steps at or after this one: known, but not yet available."""
    unordered: set[str] = field(default_factory=set)
    """Workflow steps earlier in the list that this one does not wait for: they may run at the same time."""
    item: SchemaView | None = None
    """The element schema inside a `for_each` step."""

    def resolve(self, ref: str) -> SchemaView | str:
        """The schema a reference points at, or why it doesn't resolve."""
        parts = ref[1:].split(".")
        if parts[0] == "index":
            return INDEX if self.item is not None else "$index is only available in a for_each step"
        if parts[0] == "item":
            if self.item is None:
                return "$item is only available in a for_each step"
            return self._walk("$item", self.item, parts[1:])
        if parts[0] == "steps":
            step = parts[1] if len(parts) > 1 else ""
            if step in self.steps:
                return self._walk(f"$steps.{step}", self.steps[step], parts[2:])
            if step in self.later:
                return f"step {step} runs at or after this one; refer only to earlier steps"
            if step in self.unordered:
                return f"step {step} may run at the same time as this one; add it to after"
            return f"there is no step {step}"
        return self._walk("$input", self.input, parts[1:])

    @staticmethod
    def _walk(prefix: str, view: SchemaView, path: list[str]) -> SchemaView | str:
        for name in path:
            child = view.field(name)
            if child is None:
                return f"{prefix} has no field {name}"
            view, prefix = child, f"{prefix}.{name}"
        return view

    def options(self) -> list[RefOption]:
        roots = [("$input", self.input)] + [(f"$steps.{sid}", view) for sid, view in self.steps.items()]
        if self.item is not None:
            roots += [("$item", self.item), ("$index", INDEX)]
        found: list[RefOption] = []
        for ref, view in roots:
            _collect(ref, view, OPTION_DEPTH, found)
        return found


def _collect(ref: str, view: SchemaView, depth: int, found: list[RefOption]) -> None:
    found.append(RefOption(ref, type_label(view)))
    properties = view.resolved().schema.get("properties")
    if depth == 0 or not isinstance(properties, dict):
        return
    for name in properties:
        child = view.field(name)
        if child is not None:
            _collect(f"{ref}.{name}", child, depth - 1, found)
