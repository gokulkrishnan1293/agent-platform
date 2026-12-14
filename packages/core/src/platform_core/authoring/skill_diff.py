"""Line diff between two skill bodies, for the Skill tab's diff view."""

import difflib
from dataclasses import dataclass
from typing import Literal

LineKind = Literal["same", "added", "removed", "hunk"]


@dataclass(frozen=True)
class DiffLine:
    kind: LineKind
    text: str


def skill_diff(old: str, new: str, context: int = 3) -> list[DiffLine]:
    """A unified diff as typed lines; empty when the bodies are the same."""
    raw = difflib.unified_diff(old.splitlines(), new.splitlines(), n=context, lineterm="")
    lines = []
    for line in list(raw)[2:]:  # skip the ---/+++ header
        if line.startswith("@@"):
            lines.append(DiffLine("hunk", line))
        elif line.startswith("+"):
            lines.append(DiffLine("added", line[1:]))
        elif line.startswith("-"):
            lines.append(DiffLine("removed", line[1:]))
        else:
            lines.append(DiffLine("same", line[1:]))
    return lines
