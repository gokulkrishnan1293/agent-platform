"""Rules for applications: idempotent revisions, policy checks, feedback windows, maintenance, re-pinning."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import update

from platform_db import get_engine
from platform_db.models import Episode
from platform_worker import ensure_maintenance, process_maintenance
from services.api.tests.memory.support import AGENT, drain

from .support import POLICY, app_memory, app_run, final_answer, setup

pytestmark = pytest.mark.db


def test_revisions_are_idempotent_and_the_newest_wins(client):
    setup(client)
    done = app_run(client, "claims", "C-1")
    first = client.post("/applications/claims/feedback", json=final_answer("C-1"))
    again = client.post("/applications/claims/feedback", json=final_answer("C-1"))
    assert again.status_code == 202 and again.json()["feedback_id"] == first.json()["feedback_id"]
    clash = client.post("/applications/claims/feedback", json=final_answer("C-1", quote="other"))
    assert clash.status_code == 409 and clash.json()["error"]["code"] == "revision_conflict"
    second = client.post("/applications/claims/feedback", json=final_answer("C-1", "sample", revision=2))
    drain(client)
    assert client.get(f"/feedback/{first.json()['feedback_id']}").json()["status"] == "superseded"
    latest = client.get(f"/feedback/{second.json()['feedback_id']}").json()
    assert [i["outcome"] for i in latest["items"]] == ["confirmed"]
    assert app_memory(client, "claims", kind="correction") == []
    late = client.post("/applications/claims/feedback", json=final_answer("C-1", "x", revision=1))
    assert late.status_code == 409
    listed = client.get("/applications/claims/feedback").json()
    assert [f["revision"] for f in listed["feedback"]] == [2, 1]
    assert listed["feedback"][0]["outcomes"] == {"confirmed": 1} and listed["awaiting"] == []
    assert done["status"] == "succeeded"


def test_feedback_needs_a_linked_agent_a_run_and_a_fitting_answer(client):
    setup(client)
    missing = client.post("/applications/claims/feedback", json=final_answer("NOPE"))
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "run_not_found"
    app_run(client, "audit", "C-2")
    raw = final_answer("C-2")
    wrong = client.post("/applications/audit/feedback", json=raw)
    assert wrong.status_code == 422 and wrong.json()["error"]["code"] == "invalid_final_answer"
    own = raw | {"final_answer": {"findings": [{"code": "sample", "evidence": "page 1"}]}}
    assert client.post("/applications/audit/feedback", json=own).status_code == 202
    unknown = client.post("/applications/audit/feedback", json=own | {"agent": "sample.reader"})
    assert unknown.status_code == 404 and unknown.json()["error"]["code"] == "agent_not_linked"
    assert client.get("/applications/audit/feedback").json()["awaiting"][0]["case_key"] == "C-2"


def test_a_policy_must_fit_the_pinned_version(client):
    setup(client)
    url = f"/applications/claims/agents/{AGENT}"
    bad = dict(POLICY, collections={"codes": {"match": ["code"]}}, mapper={"name": "nope", "version": "1"})
    refused = client.put(url, json={"version": "1.0.0", "feedback_policy": bad})
    assert refused.status_code == 422 and refused.json()["error"]["code"] == "invalid_policy"
    assert [p["path"] for p in refused.json()["error"]["details"]] == ["collections.codes", "mapper"]
    step = dict(POLICY, collections={"findings": {"match": ["code"], "producer_step": "nowhere"}})
    assert client.put(url, json={"version": "1.0.0", "feedback_policy": step}).status_code == 422
    assert client.put(url, json={"version": "9.9.9"}).status_code == 404


def test_the_window_sets_review_due_and_maintenance_marks_unreviewed(client):
    setup(client)
    app_run(client, "claims", "C-3")
    episode = app_memory(client, "claims", kind="episode")[0]
    due = datetime.fromisoformat(episode["body"]["review_due_at"])
    assert timedelta(days=6) < due - datetime.now(UTC) <= timedelta(days=7)
    engine = client.app.dependency_overrides[get_engine]()
    with engine.begin() as conn:
        conn.execute(update(Episode).values(review_due_at=datetime.now(UTC) - timedelta(minutes=1)))
    ensure_maintenance(engine)
    while process_maintenance(engine):
        pass
    episode = app_memory(client, "claims", kind="episode")[0]
    assert episode["body"]["review_status"] == "unreviewed"
    sent = client.post("/applications/claims/feedback", json=final_answer("C-3"))
    drain(client)
    assert client.get(f"/feedback/{sent.json()['feedback_id']}").json()["status"] == "processed"
    assert app_memory(client, "claims", kind="episode")[0]["body"]["review_status"] == "reviewed"


def test_repinning_keeps_memory_and_playground_memory_stays_out(client):
    setup(client)
    lesson = {"agent": AGENT, "kind": "lesson", "text": "Quote the page."}
    playground = client.post("/memory", json=lesson).json()
    own = client.post("/memory", json=lesson | {"application": "claims"}).json()
    assert own["scope"]["kind"] == "application"
    done = app_run(client, "claims", "C-4")
    assert done["items"][0]["memory_used"] == [own["id"]]
    assert playground["id"] not in done["items"][0]["memory_used"]
    url = f"/applications/claims/agents/{AGENT}"
    off = client.put(url, json={"version": "1.0.0", "memory_mode": "off", "feedback_policy": POLICY})
    assert off.json()["memory_mode"] == "off"
    assert client.get(f"/runs/{app_run(client, 'claims', 'C-5')['id']}").json()["memory_mode"] == "off"
    assert [m["id"] for m in app_memory(client, "claims", kind="lesson")] == [own["id"]]
    client.put("/applications/claims", json={"status": "paused"})
    paused = client.post("/applications/claims/runs", json={"agent": AGENT, "case_key": "x", "input": {}})
    assert paused.status_code == 409


def test_an_answer_the_mapper_cannot_read_fails_the_feedback(client):
    setup(client)
    app_run(client, "claims", "C-6")
    sent = client.post("/applications/claims/feedback", json=final_answer("C-6") | {"final_answer": {}})
    drain(client)
    failed = client.get(f"/feedback/{sent.json()['feedback_id']}").json()
    assert failed["status"] == "failed" and failed["error"]["code"] == "mapping_failed"
