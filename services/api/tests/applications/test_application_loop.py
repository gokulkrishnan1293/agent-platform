"""The slice 7 check: a consuming system's final answer, sent a day later, produces corrections in that
application's scope only; a second application using the same agent sees none of it."""

from datetime import timedelta

import pytest
from sqlalchemy import update

from platform_db import get_engine
from platform_db.models import Episode, Run
from services.api.tests.memory.support import drain, memory

from .support import app_memory, app_run, final_answer, setup

pytestmark = pytest.mark.db


def _a_day_ago(client, run_id: str) -> None:
    engine = client.app.dependency_overrides[get_engine]()
    with engine.begin() as conn:
        day = timedelta(days=1)
        conn.execute(
            update(Run)
            .where(Run.id == run_id)
            .values(started_at=Run.started_at - day, ended_at=Run.ended_at - day)
        )
        conn.execute(
            update(Episode).where(Episode.run_id == run_id).values(review_due_at=Episode.review_due_at - day)
        )


def test_final_answers_land_in_their_application_only(client):
    setup(client)
    for i in range(3):
        case = f"APPEAL-{i}"
        done = app_run(client, "claims", case)
        assert done["status"] == "succeeded", done.get("error")
        assert done["mode"] == "application" and done["case_key"] == case
        other = app_run(client, "audit", case)
        _a_day_ago(client, done["id"])
        sent = client.post("/applications/claims/feedback", json=final_answer(case))
        assert sent.status_code == 202, sent.json()
        assert sent.json()["run_id"] == done["id"]
        drain(client)
        feedback = client.get(f"/feedback/{sent.json()['feedback_id']}").json()
        assert feedback["status"] == "processed", feedback.get("error")
        assert [(x["outcome"], x["changed_fields"]) for x in feedback["items"]] == [
            ("corrected", ["evidence"])
        ]
    corrections = app_memory(client, "claims", kind="correction")
    assert len(corrections) == 3
    assert all(c["scope"]["kind"] == "application" for c in corrections)
    assert {c["case_key"] for c in corrections} == {"APPEAL-0", "APPEAL-1", "APPEAL-2"}
    lessons = app_memory(client, "claims", kind="lesson")
    assert len(lessons) == 1 and lessons[0]["status"] == "candidate"
    claims = client.get("/applications/claims").json()
    assert claims["agents"][0]["to_review"] == 1

    assert app_memory(client, "audit", kind="correction") == []
    assert app_memory(client, "audit", kind="lesson") == []
    assert memory(client, kind="correction") == [] and memory(client, kind="episode") == []
    episodes = app_memory(client, "audit", kind="episode")
    assert len(episodes) == 3
    assert {e["body"]["review_status"] for e in episodes} == {"awaiting_feedback"}
    reviewed = app_memory(client, "claims", kind="episode")
    assert {e["body"]["review_status"] for e in reviewed} == {"reviewed"}

    client.post(f"/memory/{lessons[0]['id']}/approve").raise_for_status()
    cited = app_run(client, "claims", "APPEAL-9")
    assert lessons[0]["id"] in cited["items"][0]["memory_used"]
    blind = app_run(client, "audit", "APPEAL-9")
    assert blind["items"][0]["memory_used"] == []
    assert other["application_id"] != done["application_id"]
