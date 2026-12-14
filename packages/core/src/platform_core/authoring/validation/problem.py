"""A problem found in an agent draft, placed on the step and field it concerns."""

from dataclasses import dataclass
from typing import Literal

Severity = Literal["error", "warning"]


@dataclass(frozen=True)
class Problem:
    severity: Severity
    code: str
    message: str
    step: str | None = None
    """Step id, or None when the problem is about the agent as a whole."""
    field: str | None = None
    """Dot path inside the step (or the agent), e.g. `inputs.page`."""


def error(code: str, message: str, step: str | None = None, field: str | None = None) -> Problem:
    return Problem("error", code, message, step, field)


def warning(code: str, message: str, step: str | None = None, field: str | None = None) -> Problem:
    return Problem("warning", code, message, step, field)
