"""Checks on one workflow step: what it runs exists and may be used, and its inputs fit what it runs."""

from platform_core.authoring.applications.catalog import AgentVersionInfo, ApplicationCatalog
from platform_core.authoring.applications.policy import policy_problems
from platform_core.authoring.validation import Problem, SchemaView, error, warning
from platform_core.authoring.validation.inputs import input_problems
from platform_core.authoring.validation.scope import Scope
from platform_core.definitions.applications import WorkflowAgentStep, WorkflowToolStep

UNKNOWN = SchemaView.of({})


def check_workflow_step(
    step: WorkflowAgentStep | WorkflowToolStep,
    scope: Scope,
    used: dict[str, str],
    catalog: ApplicationCatalog,
) -> tuple[SchemaView, list[Problem]]:
    """Problems with the step, and the schema of its output (before any `for_each` wrapping).

    `used` maps each agent to the step that already runs it; this step is added to it.
    """
    if isinstance(step, WorkflowToolStep):
        return _tool_step(step, scope, catalog)
    name, version = step.agent.name, step.agent.version
    problems = []
    if name in used:
        message = f"{name} already runs in step {used[name]}; each agent runs in one step"
        problems.append(error("agent_reused", message, step.id, "agent.name"))
    used.setdefault(name, step.id)
    info = catalog.agent_version(name, version)
    if info is None:
        problems.append(
            error("agent_version_not_found", f"no version {name}@{version}", step.id, "agent.version")
        )
        return UNKNOWN, problems + input_problems(step.id, step.inputs or {}, scope)
    problems += _pin_problems(step, info, catalog)
    target = SchemaView.of(info.definition.get("input_schema") or {})
    problems += input_problems(step.id, step.inputs or {}, scope, target, owner=f"{name}@{version}")
    return SchemaView.of(info.definition.get("output_schema") or {}), problems


def _pin_problems(
    step: WorkflowAgentStep, info: AgentVersionInfo, catalog: ApplicationCatalog
) -> list[Problem]:
    if info.status != "published":
        message = f"{info.name}@{info.version} is deprecated; pin a published version"
        return [error("version_deprecated", message, step.id, "agent.version")]
    if step.feedback_policy is None:
        return []
    found = policy_problems(step.feedback_policy, info.definition, catalog)
    return [error("invalid_policy", message, step.id, f"feedback_policy.{path}") for path, message in found]


def _tool_step(
    step: WorkflowToolStep, scope: Scope, catalog: ApplicationCatalog
) -> tuple[SchemaView, list[Problem]]:
    inputs = step.inputs or {}
    tool = catalog.tool(step.tool.name, step.tool.version)
    if tool is None:
        ref = f"{step.tool.name}@{step.tool.version}"
        problems = [error("tool_not_found", f"no active tool {ref}", step.id, "tool")]
        return UNKNOWN, problems + input_problems(step.id, inputs, scope)
    problems = input_problems(step.id, inputs, scope, SchemaView.of(tool.input_schema))
    if tool.status == "deprecated":
        problems.append(
            warning("tool_deprecated", f"{tool.name}@{tool.version} is deprecated", step.id, "tool")
        )
    return SchemaView.of(tool.output_schema), problems
