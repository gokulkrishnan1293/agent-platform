"""Read, compute and update `packages/tools/tools.lock.json` (docs/04-tools.md#versions)."""

import hashlib
import json
from pathlib import Path
from typing import Any

from platform_core.registry import RegisteredTool

LOCK_FILE = Path(__file__).resolve().parents[3] / "tools.lock.json"

Entry = dict[str, str]


class LockConflict(ValueError):
    """A locked name@version's schemas changed: bump the version instead."""


def _hash(schema: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(schema, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def lock_entries(tools: list[RegisteredTool]) -> dict[str, Entry]:
    entries = {}
    for tool in tools:
        definition = tool.definition()
        entries[tool.key] = {
            "input_schema": _hash(definition.input_schema),
            "output_schema": _hash(definition.output_schema),
        }
    return dict(sorted(entries.items()))


def read_lock(path: Path = LOCK_FILE) -> dict[str, Entry]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def updated_lock(current: dict[str, Entry], tools: list[RegisteredTool]) -> dict[str, Entry]:
    """The lock for `tools`: new versions added, removed ones dropped, changed ones refused."""
    fresh = lock_entries(tools)
    changed = sorted(key for key, entry in fresh.items() if key in current and current[key] != entry)
    if changed:
        raise LockConflict(f"schemas changed without a version bump: {', '.join(changed)}")
    return fresh
