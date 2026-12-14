"""Save-time validation of an application draft (docs/09-applications.md#rules-checked-on-save).

Like agent drafts: the draft is saved whatever its problems, each placed on its step and field, and
publishing refuses any error.
"""

from typing import Any

from pydantic import TypeAdapter

from platform_core.authoring.applications.catalog import ApplicationCatalog
from platform_core.authoring.applications.order import ancestors, last_steps, order_problems, waits_for
from platform_core.authoring.applications.output import output_problems
from platform_core.authoring.applications.steps import check_workflow_step
from platform_core.authoring.validation import DraftReport, RefOption, SchemaView, error
from platform_core.authoring.validation.scope import Scope
from platform_core.authoring.validation.step_checks import for_each_item
from platform_core.authoring.validation.structure import parse_steps, schema_problems, shape_problems
from platform_core.definitions.applications import ApplicationDefinition, WorkflowStep

_STEP: TypeAdapter[WorkflowStep] = TypeAdapter(WorkflowStep)


def validate_application(definition: dict[str, Any], catalog: ApplicationCatalog) -> DraftReport:
    steps = parse_steps(definition, _STEP)
    problems = shape_problems(definition, ApplicationDefinition) + schema_problems(definition, [])
    problems += order_problems(steps)
    waits = waits_for(steps)
    raw_input = definition.get("input_schema")
    input_view = SchemaView.of(raw_input if isinstance(raw_input, dict) else {})
    ids = {step.id for step in steps if step is not None}
    outputs: dict[str, SchemaView] = {}
    references: dict[str, list[RefOption]] = {}
    used: dict[str, str] = {}
    for step in steps:
        if step is None:
            continue
        if step.id in outputs:
            problems.append(error("duplicate_id", f"another step is already called {step.id}", step.id, "id"))
            continue
        before = ancestors(waits, step.id)
        scope = Scope(input_view, {name: outputs[name] for name in before if name in outputs})
        scope.unordered, scope.later = set(outputs) - before, ids - set(outputs)
        scope.item, item_problems = for_each_item(step, scope)
        references[step.id] = scope.options()
        output, step_problems = check_workflow_step(step, scope, used, catalog)
        problems += item_problems + step_problems
        outputs[step.id] = output.array_of() if step.for_each else output
    everything = Scope(input_view, outputs)
    problems += output_problems(definition, everything, last_steps(waits))
    return DraftReport(problems, references, [o for o in everything.options() if o.ref.startswith("$steps.")])
