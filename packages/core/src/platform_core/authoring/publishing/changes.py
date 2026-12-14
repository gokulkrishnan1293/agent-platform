"""What changed between the last published version and the draft, for the publish dialog."""

from dataclasses import dataclass
from typing import Any

from platform_core.authoring.publishing.contract_change import breaking_changes
from platform_core.authoring.publishing.versions import propose_version


@dataclass(frozen=True)
class PublishChanges:
    base_version: str | None
    proposed_version: str
    breaking: list[str]
    steps_added: list[str]
    steps_removed: list[str]
    skills: list[str]
    """`step: skill vN → vM` for each step whose skill reference changed."""
    tools_added: list[str]
    tools_removed: list[str]
    model: str | None
    """`old → new` when the agent's default model changed."""


def summarize_changes(
    base: dict[str, Any] | None, base_version: str | None, draft: dict[str, Any]
) -> PublishChanges:
    old = base or {}
    breaking: list[str] = []
    if base is not None:
        for side in ("input", "output"):
            key = f"{side}_schema"
            breaking += breaking_changes(old.get(key) or {}, draft.get(key) or {}, side)
    old_steps, new_steps = steps_by_id(old), steps_by_id(draft)
    old_skills, new_skills = _skills(old_steps), _skills(new_steps)
    skills = [
        f"{step}: {old_skills.get(step, 'none')} → {skill}"
        for step, skill in new_skills.items()
        if base is not None and old_skills.get(step) != skill
    ]
    old_tools, new_tools = tool_keys(old_steps), tool_keys(new_steps)
    old_model, new_model = _model(old), _model(draft)
    return PublishChanges(
        base_version=base_version,
        proposed_version=propose_version(base_version, bool(breaking)),
        breaking=breaking,
        steps_added=[s for s in new_steps if s not in old_steps],
        steps_removed=[s for s in old_steps if s not in new_steps],
        skills=skills,
        tools_added=sorted(new_tools - old_tools),
        tools_removed=sorted(old_tools - new_tools),
        model=f"{old_model or 'none'} → {new_model or 'none'}" if base and old_model != new_model else None,
    )


def steps_by_id(definition: dict[str, Any]) -> dict[str, dict[str, Any]]:
    steps = definition.get("steps") or []
    return {s["id"]: s for s in steps if isinstance(s, dict) and isinstance(s.get("id"), str)}


def _skills(steps: dict[str, dict[str, Any]]) -> dict[str, str]:
    found = {sid: s.get("skill") for sid, s in steps.items() if s.get("type") == "agent"}
    return {sid: f"{ref['name']} v{ref['version']}" for sid, ref in found.items() if isinstance(ref, dict)}


def tool_keys(steps: dict[str, dict[str, Any]]) -> set[str]:
    refs = [s["tool"] for s in steps.values() if isinstance(s.get("tool"), dict)]
    refs += [ref for s in steps.values() for ref in s.get("tools") or [] if isinstance(ref, dict)]
    return {f"{ref.get('name')}@{str(ref.get('version', '')).split('.')[0]}" for ref in refs}


def _model(definition: dict[str, Any]) -> str | None:
    model = definition.get("model")
    return model.get("name") if isinstance(model, dict) else None
