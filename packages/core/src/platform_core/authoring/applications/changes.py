"""What changed between the live version and an application draft, for the publish dialog."""

from dataclasses import dataclass
from typing import Any

from platform_core.authoring.publishing import breaking_changes, propose_version
from platform_core.authoring.publishing.changes import steps_by_id, tool_keys


@dataclass(frozen=True)
class ApplicationChanges:
    live_version: str | None
    proposed_version: str
    """After the newest published version, which may be newer than the live one."""
    same_as_live: bool
    breaking: list[str]
    steps_added: list[str]
    steps_removed: list[str]
    agents: list[str]
    """`name: 1.0.0 → 1.2.0`, `name: added at 0.3.0`, `name: removed`, `name: memory on → off`, …"""
    tools_added: list[str]
    tools_removed: list[str]


def summarize_application_changes(
    live: dict[str, Any] | None, live_version: str | None, latest: str | None, draft: dict[str, Any]
) -> ApplicationChanges:
    old = live or {}
    breaking: list[str] = []
    if live is not None:
        for side in ("input", "output"):
            key = f"{side}_schema"
            breaking += breaking_changes(old.get(key) or {}, draft.get(key) or {}, side)
    old_steps, new_steps = steps_by_id(old), steps_by_id(draft)
    old_tools, new_tools = tool_keys(old_steps), tool_keys(new_steps)
    return ApplicationChanges(
        live_version=live_version,
        proposed_version=propose_version(latest, bool(breaking)),
        same_as_live=live is not None and _unversioned(live) == _unversioned(draft),
        breaking=breaking,
        steps_added=[s for s in new_steps if s not in old_steps],
        steps_removed=[s for s in old_steps if s not in new_steps],
        agents=_agent_changes(old_steps, new_steps),
        tools_added=sorted(new_tools - old_tools),
        tools_removed=sorted(old_tools - new_tools),
    )


def _unversioned(definition: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in definition.items() if key != "version"}


def _agent_changes(old_steps: dict[str, dict[str, Any]], new_steps: dict[str, dict[str, Any]]) -> list[str]:
    old, new = _agent_steps(old_steps), _agent_steps(new_steps)
    found = [f"{name}: removed" for name in sorted(old.keys() - new.keys())]
    for name, step in sorted(new.items()):
        before = old.get(name)
        if before is None:
            found.append(f"{name}: added at {step['agent'].get('version')}")
            continue
        if before["agent"].get("version") != step["agent"].get("version"):
            found.append(f"{name}: {before['agent'].get('version')} → {step['agent'].get('version')}")
        was, now = before.get("memory_mode", "on"), step.get("memory_mode", "on")
        if was != now:
            found.append(f"{name}: memory {was} → {now}")
        if before.get("feedback_policy") != step.get("feedback_policy"):
            found.append(f"{name}: feedback policy changed")
    return found


def _agent_steps(steps: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Agent steps by the agent they run."""
    found = [s for s in steps.values() if s.get("type") == "agent" and isinstance(s.get("agent"), dict)]
    return {s["agent"].get("name"): s for s in found}
