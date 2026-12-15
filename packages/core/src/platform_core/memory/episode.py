"""Building an episode from a finished run's events: structure only, no record text (stage 1)."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

SKIPPED_ARGS = ("_id", "document", "blob")


@dataclass(frozen=True)
class Event:
    kind: str
    step_id: str | None
    data: dict[str, Any]


def _leaves(value: Any) -> set[str]:
    if isinstance(value, dict):
        return {leaf for v in value.values() for leaf in _leaves(v)}
    if isinstance(value, list):
        return {leaf for v in value for leaf in _leaves(v)}
    return {json.dumps(value)}


def _fetch(event: Event, output_leaves: set[str]) -> dict[str, Any]:
    args = event.data.get("args") or {}
    shown = {k: v for k, v in args.items() if not k.endswith(SKIPPED_ARGS) and not isinstance(v, dict | list)}
    ref = event.data["tool"] + "(" + ", ".join(f"{k}={v}" for k, v in sorted(shown.items())) + ")"
    cited = bool(shown) and all(json.dumps(v) in output_leaves for v in shown.values())
    return dict(ref=ref, label=event.data["tool"], cited=cited)


def episode_body(events: list[Event], output: Any, usage: dict[str, Any] | None) -> dict[str, Any]:
    tools: dict[str, Counter[str]] = defaultdict(Counter)
    turns: Counter[str] = Counter()
    invalid: Counter[str] = Counter()
    recovered: set[str] = set()
    leaves = _leaves(output)
    fetched = []
    for event in events:
        step = event.step_id or ""
        if event.kind == "tool_call":
            tools[step][event.data.get("tool", "?")] += 1
            if event.data.get("called_by") == "model" and event.data.get("status") == "ok":
                fetched.append(_fetch(event, leaves))
        elif event.kind == "model_call":
            turns[step] += 1
        elif event.kind == "validation" and step:
            if event.data.get("passed") is False:
                invalid[step] += 1
            elif invalid[step]:
                recovered.add(step)
    order = list(dict.fromkeys(e.step_id for e in events if e.kind == "step_started" and e.step_id))
    steps = [dict(step_id=s, tool_calls=dict(tools[s]), turns=turns[s]) for s in order]
    retries = [dict(step_id=s, changed_result=s in recovered) for s in invalid]
    unique = list({f["ref"]: f for f in fetched}.values())[:50]
    # Episodes are written for succeeded runs only, so the run output passed validation.
    body = dict(steps=steps, fetched=unique, retries=retries, validation_passed=True)
    return body | ({"usage": usage} if usage else {})


def episode_text(keys: dict[str, Any], body: dict[str, Any], items: dict[str, int]) -> str:
    task = ", ".join(f"{k}={v}" for k, v in keys.items()) or "this task"
    tools = Counter[str]()
    for step in body["steps"]:
        tools.update(step["tool_calls"])
    used = ", ".join(f"{name} x{n}" for name, n in tools.most_common(5)) or "no tools"
    cited = sum(1 for f in body["fetched"] if f["cited"])
    made = ", ".join(f"{n} {name}" for name, n in items.items()) or "no items"
    steps = len(body["steps"])
    return f"Episode for {task}: {steps} steps, {used}; {cited} fetched objects cited; returned {made}."
