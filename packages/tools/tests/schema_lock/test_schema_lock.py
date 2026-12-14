"""CI fails when a tool's schemas change without a version bump, or a tool version isn't locked."""

import pytest

import platform_tools
from platform_tools.schema_lock import LockConflict, lock_entries, read_lock, updated_lock


def test_every_tool_version_is_locked_and_unchanged() -> None:
    tools = platform_tools.load().all()
    fresh, locked = lock_entries(tools), read_lock()
    unlocked = sorted(set(fresh) - set(locked))
    assert not unlocked, f"not in tools.lock.json, run `make tools-lock`: {unlocked}"
    changed = sorted(key for key in fresh if fresh[key] != locked[key])
    assert not changed, f"schemas changed without a version bump: {changed}"


def test_update_refuses_a_changed_entry() -> None:
    tools = platform_tools.load().all()
    current = lock_entries(tools)
    current["read_page@1.0.0"] = {"input_schema": "0" * 64, "output_schema": "0" * 64}
    with pytest.raises(LockConflict):
        updated_lock(current, tools)
    assert updated_lock({"gone@1.0.0": {}}, tools) == lock_entries(tools)


def test_every_tool_definition_is_a_valid_contract() -> None:
    for tool in platform_tools.load().all():
        assert tool.definition().status == "active"
