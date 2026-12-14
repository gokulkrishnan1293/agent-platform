"""The slice 6 check: three corrections on similar cases yield a candidate lesson. Approved, it is loaded
and cited; memory `off` runs never see it."""

import pytest

from platform_core.definitions.memory import MemoryItem
from scripts.playground_demo import seed

from .support import correct, memory, run

pytestmark = pytest.mark.db


def test_corrections_become_a_lesson_that_is_loaded_and_cited(client):
    seed(client)
    for i in range(3):
        done = run(client, f"Chest pain case {i}")
        assert done["status"] == "succeeded", done.get("error")
        assert done["case_key"].startswith("sha256:")
        feedback = correct(client, done["id"])
        assert feedback["status"] == "processed"
        assert [(x["outcome"], x["changed_fields"]) for x in feedback["items"]] == [
            ("corrected", ["evidence"])
        ]
        lessons = memory(client, kind="lesson")
        assert len(lessons) == (1 if i == 2 else 0)
    assert len(memory(client, kind="episode")) == 3 and len(memory(client, kind="correction")) == 3
    lesson = lessons[0]
    MemoryItem.model_validate({k: v for k, v in lesson.items() if k != "flag"})
    assert lesson["status"] == "candidate" and lesson["case_count"] == 3
    assert "reviewers changed evidence" in lesson["text"]
    agents = {a["name"]: a for a in client.get("/agents").json()}
    assert agents["sample.coder"]["to_review"] == 1 and agents["sample.reader"]["to_review"] == 0

    approved = client.post(f"/memory/{lesson['id']}/approve", json={"note": "right"})
    assert approved.json()["status"] == "active"
    cited = run(client, "Chest pain case 9")
    assert lesson["id"] in cited["items"][0]["memory_used"]
    events = client.get(f"/runs/{cited['id']}/events?after=0").json()
    read = next(e for e in events if e["kind"] == "memory_read")
    assert (
        read["data"]["items"][0]["memory_id"] == lesson["id"] and read["data"]["items"][0]["kind"] == "lesson"
    )
    calls = [e for e in events if e["kind"] == "model_call"]
    assert calls[0]["data"]["context"]["memory"] > 0
    assert client.get(f"/memory/{lesson['id']}").json()["uses"] == 1

    blind = run(client, "Chest pain case 10", memory_mode="off")
    assert blind["items"][0]["memory_used"] == []
    kinds = {e["kind"] for e in client.get(f"/runs/{blind['id']}/events?after=0").json()}
    assert "memory_read" not in kinds and "memory_write" not in kinds


def test_confirmed_items_credit_the_memory_they_cited(client):
    seed(client)
    written = client.post(
        "/memory", json={"agent": "sample.coder", "kind": "lesson", "text": "Quote the page."}
    )
    assert written.status_code == 201
    done = run(client, "Fever")
    assert done["items"][0]["memory_used"] == [written.json()["id"]]
    output = client.get(f"/runs/{done['id']}").json()["output"]
    client.post(f"/runs/{done['id']}/feedback", json={"output": output})
    from .support import drain

    drain(client)
    assert client.get(f"/memory/{written.json()['id']}").json()["helped"] == 1
