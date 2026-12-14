"""Checks on the agent as a whole: models, output reference, memory keys and item collections."""

from typing import Any

from platform_core.authoring.validation.catalog import DraftCatalog
from platform_core.authoring.validation.problem import Problem, error, warning
from platform_core.authoring.validation.schema_view import SchemaView
from platform_core.authoring.validation.scope import Scope
from platform_core.definitions.agents import AgentStep, Step, item_collections


def model_problems(
    definition: dict[str, Any], steps: list[Step | None], catalog: DraftCatalog
) -> list[Problem]:
    model = definition.get("model")
    default = model.get("name") if isinstance(model, dict) else None
    listed = catalog.models()
    problems = []
    if default and listed is not None and default not in listed:
        problems.append(warning("model_not_listed", f"the proxy doesn't list {default}", None, "model.name"))
    for step in steps:
        if not isinstance(step, AgentStep):
            continue
        own = step.model.name if step.model else None
        if not (own or default):
            message = "pick a model for the agent or this step"
            problems.append(error("model_missing", message, step.id, "model"))
        elif own and listed is not None and own not in listed:
            message = f"the proxy doesn't list {own}"
            problems.append(warning("model_not_listed", message, step.id, "model.name"))
    return problems


def reference_problems(definition: dict[str, Any], scope: Scope) -> list[Problem]:
    """The output reference and memory keys, resolved after every step."""
    found = [("output", definition.get("output"))]
    memory = definition.get("memory")
    memory = memory if isinstance(memory, dict) else {}
    found += [(f"memory.keys.{k}", v) for k, v in (memory.get("keys") or {}).items()]
    found += [(f"memory.search_from.{i}", v) for i, v in enumerate(memory.get("search_from") or [])]
    problems = []
    for where, ref in found:
        if isinstance(ref, str):
            resolved = scope.resolve(ref)
            if isinstance(resolved, str):
                problems.append(error("bad_reference", f"{ref}: {resolved}", None, where))
    return problems


def collection_problems(definition: dict[str, Any]) -> list[Problem]:
    schema = definition.get("output_schema")
    if not isinstance(schema, dict):
        return []
    try:
        collections = item_collections(schema)
    except ValueError:
        return []  # reported by the shape check
    problems = []
    for name, collection in collections.items():
        view: SchemaView | None = SchemaView.of(schema)
        for part in collection.path.split("."):
            view = view.field(part) if view is not None else None
        if view is None or view.items() is None:
            message = f"item collection {name}: {collection.path} is not a list in the output schema"
            problems.append(error("bad_collection", message, None, "output_schema"))
    return problems
