"""Checks on one step against the registry and the steps before it."""

from platform_core.authoring.validation.catalog import DraftCatalog
from platform_core.authoring.validation.inputs import input_problems
from platform_core.authoring.validation.problem import Problem, error, warning
from platform_core.authoring.validation.schema_view import SchemaView
from platform_core.authoring.validation.scope import Scope
from platform_core.definitions.agents import AgentStep, Step, StepBase
from platform_core.definitions.applications import WorkflowStepBase


def for_each_item(step: StepBase | WorkflowStepBase, scope: Scope) -> tuple[SchemaView | None, list[Problem]]:
    """The element schema `$item` gets, and problems with the `for_each` reference."""
    if step.for_each is None:
        return None, []
    resolved = scope.resolve(step.for_each)
    if isinstance(resolved, str):
        message = f"{step.for_each}: {resolved}"
        return SchemaView.of({}), [error("bad_reference", message, step.id, "for_each")]
    items = resolved.items()
    if items is None:
        message = f"{step.for_each} is not a list; for_each needs one"
        return SchemaView.of({}), [error("not_a_list", message, step.id, "for_each")]
    return items, []


def check_step(step: Step, scope: Scope, catalog: DraftCatalog) -> tuple[SchemaView, list[Problem]]:
    """Problems with the step, and the schema of its output (before any `for_each` wrapping)."""
    inputs = step.inputs or {}
    if isinstance(step, AgentStep):
        return SchemaView.of(step.output_schema), _agent_step(step, scope, catalog) + input_problems(
            step.id, inputs, scope
        )
    tool = catalog.tool(step.tool.name, step.tool.version)
    if tool is None:
        ref = f"{step.tool.name}@{step.tool.version}"
        problems = [error("tool_not_found", f"no active tool {ref}", step.id, "tool")]
        return SchemaView.of({}), problems + input_problems(step.id, inputs, scope)
    problems = input_problems(step.id, inputs, scope, SchemaView.of(tool.input_schema))
    if tool.status == "deprecated":
        message = f"{tool.name}@{tool.version} is deprecated"
        problems.append(warning("tool_deprecated", message, step.id, "tool"))
    return SchemaView.of(tool.output_schema), problems


def _agent_step(step: AgentStep, scope: Scope, catalog: DraftCatalog) -> list[Problem]:
    problems = []
    if not catalog.skill_version_exists(step.skill.name, step.skill.version):
        ref = f"{step.skill.name}@{step.skill.version}"
        problems.append(error("skill_not_found", f"no skill version {ref}", step.id, "skill"))
    for index, tool_ref in enumerate(step.tools or []):
        if catalog.tool(tool_ref.name, tool_ref.version) is None:
            message = f"no active tool {tool_ref.name}@{tool_ref.version}"
            problems.append(error("tool_not_found", message, step.id, f"tools.{index}"))
    return problems
