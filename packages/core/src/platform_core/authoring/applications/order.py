"""Workflow order from `after`: what each step waits for, what runs before it, and where the workflow ends.

`after` omitted means the previous step in the list; a step may only wait for earlier steps, so the list
order is always a valid run order (docs/09-applications.md#order-linear-and-parallel).
"""

from platform_core.authoring.validation import Problem, error
from platform_core.definitions.applications import WorkflowStepBase


def waits_for(steps: list[WorkflowStepBase | None]) -> dict[str, list[str]]:
    """Each step's `after` as it runs: the default filled in, and steps that aren't earlier left out."""
    waits: dict[str, list[str]] = {}
    previous: str | None = None
    for step in steps:
        if step is None or step.id in waits:
            continue
        named = step.after if step.after is not None else ([previous] if previous else [])
        waits[step.id] = [name for name in named if name in waits]
        previous = step.id
    return waits


def order_problems(steps: list[WorkflowStepBase | None]) -> list[Problem]:
    ids = {step.id for step in steps if step is not None}
    earlier: set[str] = set()
    problems = []
    for step in steps:
        if step is None:
            continue
        for index, name in enumerate(step.after or []):
            where = f"after.{index}"
            if name == step.id:
                problems.append(error("bad_after", "a step can't wait for itself", step.id, where))
            elif name in ids and name not in earlier:
                message = f"{name} comes later in the list; a step can only wait for earlier steps"
                problems.append(error("bad_after", message, step.id, where))
            elif name not in ids:
                problems.append(error("bad_after", f"there is no step {name}", step.id, where))
        earlier.add(step.id)
    return problems


def ancestors(waits: dict[str, list[str]], step_id: str) -> set[str]:
    """Every step that has finished before this one starts, directly or through others."""
    found: set[str] = set()
    pending = list(waits.get(step_id, []))
    while pending:
        name = pending.pop()
        if name not in found:
            found.add(name)
            pending += waits.get(name, [])
    return found


def last_steps(waits: dict[str, list[str]]) -> list[str]:
    """Steps no other step waits for, in list order: the workflow ends with them."""
    waited_on = {name for names in waits.values() for name in names}
    return [step for step in waits if step not in waited_on]
