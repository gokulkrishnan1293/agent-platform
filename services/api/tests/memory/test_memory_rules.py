"""The rules that make memory safe: revisions, frozen snapshots, identifier check, reset, demotion."""

import pytest
from sqlalchemy import update

from platform_db import get_engine
from platform_db.models import Memory
from scripts.playground_demo import seed

from .support import AGENT, correct, drain, memory, run

pytestmark = pytest.mark.db
LESSON = {"agent": AGENT, "kind": "lesson", "text": "Quote the page that supports the code."}


def test_a_newer_revision_replaces_the_earlier_effects(client):
    seed(client)
    done = run(client, "Headache")
    first = correct(client, done["id"], "wrong quote")
    assert first["revision"] == 1 and len(memory(client, kind="correction")) == 1
    second = correct(client, done["id"], "sample")
    assert second["revision"] == 2 and [i["outcome"] for i in second["items"]] == ["confirmed"]
    assert client.get(f"/feedback/{first['id']}").json()["status"] == "superseded"
    assert memory(client, kind="correction") == []
    episode = memory(client, kind="episode")[0]
    assert episode["body"]["review_status"] == "reviewed"
    assert episode["body"]["outcome_counts"] == {"confirmed": 1}


def test_feedback_needs_a_succeeded_playground_run_and_a_valid_output(client):
    seed(client)
    done = run(client, "Cough")
    bad = client.post(f"/runs/{done['id']}/feedback", json={"output": {"findings": []}})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "invalid_output"
    assert (
        client.post(
            "/runs", json={"agent": AGENT, "input": {"pages": []}, "memory_mode": "frozen"}
        ).status_code
        == 422
    )


def test_frozen_eval_runs_read_the_snapshot_and_write_nothing(client):
    seed(client)
    lesson = client.post("/memory", json=LESSON).json()
    eval_set = client.post(f"/agents/{AGENT}/eval-sets", json={"name": "frozen"}).json()
    case = {"input": {"pages": [{"page": 1, "text": "x"}]}, "expected": {"findings": []}}
    client.post(f"/eval-sets/{eval_set['id']}/cases", json=case)
    started = client.post(
        "/eval-runs", json={"eval_set": eval_set["id"], "version": "1.0.0", "memory_mode": "frozen"}
    )
    assert started.status_code == 202, started.json()
    client.post(f"/memory/{lesson['id']}/retire")
    drain(client)
    result = client.get(f"/eval-runs/{started.json()['eval_run_id']}").json()["results"][0]
    events = client.get(f"/runs/{result['run_id']}/events?after=0").json()
    read = next(e for e in events if e["kind"] == "memory_read")
    assert [i["memory_id"] for i in read["data"]["items"]] == [lesson["id"]]
    assert not any(e["kind"] == "memory_write" for e in events)
    assert client.get(f"/memory/{lesson['id']}").json()["uses"] == 0


def test_identifier_check_edit_and_reset(client):
    seed(client)
    refused = client.post("/memory", json=LESSON | {"text": "Call the patient at 555-123-4567"})
    assert refused.status_code == 422 and refused.json()["error"]["details"] == ["phone"]
    lesson = client.post("/memory", json=LESSON).json()
    edited = client.patch(f"/memory/{lesson['id']}", json={"text": "Quote the exact line."}).json()
    assert edited["text"] == "Quote the exact line."
    assert [r["action"] for r in client.get(f"/memory/{lesson['id']}").json()["reviews"]] == [
        "create",
        "edit",
    ]
    assert client.post(f"/memory/{lesson['id']}/approve").status_code == 409
    run(client, "Rash")
    assert client.post(f"/agents/{AGENT}/memory/reset").json() == {"removed": 2}
    assert memory(client) == []


def test_a_lesson_that_hurts_goes_back_to_candidate(client):
    seed(client)
    lesson = client.post("/memory", json=LESSON).json()
    engine = client.app.dependency_overrides[get_engine]()
    with engine.begin() as db:
        db.execute(update(Memory).where(Memory.id == lesson["id"]).values(hurt=1))
    done = run(client, "Back pain")
    correct(client, done["id"], "another quote")
    demoted = client.get(f"/memory/{lesson['id']}").json()
    assert demoted["hurt"] == 2 and demoted["status"] == "candidate"
    assert demoted["flag"] == "demoted: hurt 2, helped 0"


def test_latest_feedback_names_the_collections(client):
    seed(client)
    done = run(client, "Nausea")
    view = client.get(f"/runs/{done['id']}/feedback").json()
    assert view == {"collections": {"findings": "findings"}, "feedback": None}
    correct(client, done["id"])
    assert client.get(f"/runs/{done['id']}/feedback").json()["feedback"]["revision"] == 1
