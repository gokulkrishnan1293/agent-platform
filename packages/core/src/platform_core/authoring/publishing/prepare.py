"""Turning a valid draft into a publishable version: checks, then tool versions resolved to exact.

The eval gate is checked by the caller, which has the eval runs (docs/07-evaluation.md#the-publish-gate).
"""

import copy
import re
from dataclasses import dataclass
from typing import Any

from platform_core.authoring.publishing.definition_hash import definition_hash
from platform_core.authoring.publishing.versions import semver_key
from platform_core.authoring.validation import DraftCatalog, DraftReport, Problem, error

SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


@dataclass(frozen=True)
class PublishPlan:
    version: str
    definition: dict[str, Any]
    definition_hash: str
    tools: list[tuple[str, str]]
    skills: list[tuple[str, int]]


class PublishRefused(Exception):
    def __init__(self, problems: list[Problem]) -> None:
        super().__init__("; ".join(p.message for p in problems))
        self.problems = problems


def prepare_publish(
    draft: dict[str, Any],
    report: DraftReport,
    catalog: DraftCatalog,
    version: str,
    latest: str | None,
    check_models: bool,
) -> PublishPlan:
    """The version to store, or PublishRefused with every reason. `check_models` is off without a proxy."""
    problems = [p for p in report.problems if p.severity == "error"] + version_problems(version, latest)
    definition = copy.deepcopy(draft) | {"version": version}
    steps = definition.get("steps") or []
    skills: list[tuple[str, int]] = []
    for step in (s for s in steps if s.get("type") == "agent"):
        skill = step["skill"]
        if skill["version"] == "draft":
            message = f"skill {skill['name']} is a draft; publish it first"
            problems.append(error("skill_unpublished", message, step["id"], "skill"))
        else:
            skills.append((skill["name"], skill["version"]))
    if check_models:
        problems += _model_problems(definition, catalog)
    tools = resolve_tools(steps, catalog)
    if problems:
        raise PublishRefused(problems)
    plan_tools = sorted(set(tools))
    return PublishPlan(version, definition, definition_hash(definition), plan_tools, sorted(set(skills)))


def version_problems(version: str, latest: str | None) -> list[Problem]:
    """A publish version must be semver and newer than the latest published one."""
    if not SEMVER.match(version):
        return [error("bad_version", f"{version} is not a semver version like 1.2.0")]
    if latest is not None and semver_key(version) <= semver_key(latest):
        return [error("bad_version", f"{version} must be newer than {latest}")]
    return []


def _model_problems(definition: dict[str, Any], catalog: DraftCatalog) -> list[Problem]:
    listed = catalog.models()
    default = (definition.get("model") or {}).get("name")
    agent_steps = [s for s in definition.get("steps") or [] if s.get("type") == "agent"]
    names: set[str] = {n for s in agent_steps if (n := (s.get("model") or {}).get("name") or default)}
    if names and listed is None:
        return [error("models_unavailable", "the proxy's model list can't be read; publish blocked")]
    unlisted = sorted(n for n in names if n not in (listed or []))
    return [error("model_not_listed", f"the proxy doesn't list {name}") for name in unlisted]


def resolve_tools(steps: list[dict[str, Any]], catalog: DraftCatalog) -> list[tuple[str, str]]:
    """Rewrite every tool reference in place to its exact version; returns what was resolved."""
    refs = [s["tool"] for s in steps if s.get("type") == "tool"]
    refs += [ref for s in steps if s.get("type") == "agent" for ref in s.get("tools") or []]
    resolved = []
    for ref in refs:
        tool = catalog.tool(ref["name"], ref["version"])
        if tool is not None:  # unresolvable tools are already errors in the report
            ref["version"] = tool.version
            resolved.append((tool.name, tool.version))
    return resolved
