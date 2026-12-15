"""The slice 11 check: lessons the agent writes are deduplicated, count distinct cases, activate after three,
and are found mid-task by `recall_memory`; memory `off` runs are offered neither tool."""

import pytest

from platform_core.definitions.memory import MemoryItem
from platform_core.definitions.runs import MemoryWriteData
from scripts.playground_demo import seed

from .support import memory
from .tools_support import memory_events, publish_with_tools, run_version, written

pytestmark = pytest.mark.db


def test_a_lesson_the_agent_writes_activates_after_three_cases_and_is_recalled(client):
    seed(client)
    version = publish_with_tools(client, max_items=0)  # recall only: nothing is preloaded

    first = run_version(client, version, "Chest pain case 1")
    saved = written(client, first["id"])
    MemoryWriteData.model_validate(saved)
    assert saved["result"] == "saved"
    (lesson,) = memory(client, written_by="agent")
    MemoryItem.model_validate(lesson)
    assert (lesson["status"], lesson["case_count"], lesson["text"]) == ("candidate", 1, "Lesson about pages.")
    assert lesson["body"] == {"producer_step": "classify"}

    again = run_version(client, version, "Chest pain case 1")
    assert (written(client, again["id"])["result"], written(client, again["id"])["reason"]) == (
        "already_known",
        "same_case",
    )
    for i in (2, 3):
        done = run_version(client, version, f"Chest pain case {i}")
        assert written(client, done["id"])["result"] == "supported"
    (lesson,) = memory(client, written_by="agent")
    assert (lesson["status"], lesson["case_count"]) == ("active", 3)
    assert len(lesson["provenance"]["case_keys"]) == 3

    fourth = run_version(client, version, "Chest pain case 4")
    (read,) = memory_events(client, fourth["id"], "memory_read", "recall_memory")
    assert read["query"].startswith("pages") and [i["memory_id"] for i in read["items"]] == [lesson["id"]]
    assert lesson["id"] in fourth["items"][0]["memory_used"]
    assert written(client, fourth["id"])["reason"] == "given_to_this_run"
    assert client.get(f"/memory/{lesson['id']}").json()["case_count"] == 3


def test_memory_off_runs_are_offered_neither_tool(client):
    seed(client)
    version = publish_with_tools(client)
    blind = run_version(client, version, "Fever", memory_mode="off")
    events = client.get(f"/runs/{blind['id']}/events?after=0").json()
    assert not any(e["kind"] in ("memory_read", "memory_write") for e in events)
    calls = [n for e in events if e["kind"] == "model_call" for n in e["data"]["tool_calls_requested"]]
    assert calls == ["submit_output"]
    assert memory(client, written_by="agent") == []


def test_unverified_candidates_are_recalled_only_when_the_policy_allows(client):
    seed(client)
    version = publish_with_tools(
        client, max_items=0, recall_tool={"enabled": True, "include_candidates": True}
    )
    run_version(client, version, "Cough")
    (lesson,) = memory(client, written_by="agent")
    second = run_version(client, version, "Rash")
    (read,) = memory_events(client, second["id"], "memory_read", "recall_memory")
    assert [i["memory_id"] for i in read["items"]] == [lesson["id"]]
    assert written(client, second["id"])["reason"] == "given_to_this_run"
    assert client.get(f"/memory/{lesson['id']}").json()["status"] == "candidate"
