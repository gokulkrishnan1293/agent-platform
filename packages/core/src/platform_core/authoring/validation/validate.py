"""Save-time validation of an agent draft (docs/03-agents.md#versions-drafts-and-publishing).

A draft is saved even when it has problems; each problem names the step and field it concerns so the
builder can mark the node. Publishing refuses a draft with any error.
"""

from dataclasses import dataclass, field
from typing import Any

from platform_core.authoring.validation.agent_checks import (
    collection_problems,
    model_problems,
    reference_problems,
)
from platform_core.authoring.validation.catalog import DraftCatalog
from platform_core.authoring.validation.problem import Problem, error
from platform_core.authoring.validation.reasoning_checks import reasoning_problems
from platform_core.authoring.validation.schema_view import SchemaView
from platform_core.authoring.validation.scope import RefOption, Scope
from platform_core.authoring.validation.step_checks import check_step, for_each_item
from platform_core.authoring.validation.structure import parse_steps, schema_problems, shape_problems


@dataclass(frozen=True)
class DraftReport:
    problems: list[Problem]
    references: dict[str, list[RefOption]] = field(default_factory=dict)
    """Per step id: the references its inputs may use, with their types."""
    outputs: list[RefOption] = field(default_factory=list)
    """References the agent's `output` may use (every step's output)."""

    @property
    def has_errors(self) -> bool:
        return any(p.severity == "error" for p in self.problems)


def validate_draft(definition: dict[str, Any], catalog: DraftCatalog) -> DraftReport:
    steps = parse_steps(definition)
    problems = shape_problems(definition) + schema_problems(definition, steps)
    input_schema = definition.get("input_schema")
    scope = Scope(SchemaView.of(input_schema if isinstance(input_schema, dict) else {}))
    scope.later = {s.id for s in steps if s is not None}
    references: dict[str, list[RefOption]] = {}
    for step in steps:
        if step is None:
            continue
        if step.id in scope.steps:
            problems.append(error("duplicate_id", f"another step is already called {step.id}", step.id, "id"))
            continue
        scope.item, item_problems = for_each_item(step, scope)
        references[step.id] = scope.options()
        output, step_problems = check_step(step, scope, catalog)
        problems += item_problems + step_problems
        scope.steps[step.id] = output.array_of() if step.for_each else output
        scope.item = None
        scope.later.discard(step.id)
    problems += model_problems(definition, steps, catalog)
    problems += reasoning_problems(definition, steps)
    problems += reference_problems(definition, scope) + collection_problems(definition)
    outputs = [o for o in scope.options() if o.ref.startswith("$steps.")]
    return DraftReport(problems, references, outputs)
