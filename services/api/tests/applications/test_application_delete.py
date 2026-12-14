"""Deleting applications: calls get 404, the name is freed, history is kept; old pins can't go live."""

import pytest

from services.api.tests.memory.support import AGENT

from .support import app_run, final_answer, publish, setup

pytestmark = pytest.mark.db


def test_delete_stops_calls_and_frees_the_name(client) -> None:
    setup(client)
    child = app_run(client, "claims", "case-1")
    assert client.delete("/applications/claims").status_code == 204
    assert client.get("/applications/claims").status_code == 404
    assert "claims" not in {a["name"] for a in client.get("/applications").json()}
    body = {"case_key": "case-2", "input": {"pages": [{"page": 1, "text": "Chest pain"}]}}
    sent = client.post("/applications/claims/runs", json=body)
    assert sent.status_code == 404 and sent.json()["error"]["code"] == "application_not_found"
    assert client.post("/applications/claims/feedback", json=final_answer("case-1")).status_code == 404
    assert client.get(f"/runs/{child['id']}").status_code == 200
    assert [a["name"] for a in client.get(f"/agents/{AGENT}").json()["applications"]] == ["audit"]

    again = client.post("/applications", json={"name": "claims"})
    assert again.status_code == 201 and again.json()["live_version"] is None


def test_a_version_pinning_a_deleted_agent_cannot_go_live(client) -> None:
    setup(client)
    client.post(f"/agents/{AGENT}/copy", json={"name": "coder"}).raise_for_status()
    published = {"version": "1.0.0", "ungated": True}
    client.post("/agents/coder/draft/publish", json=published).raise_for_status()
    first = client.get("/applications/audit").json()["live_version"]
    draft = client.get("/applications/audit/draft").json()["definition"]
    draft["steps"][0]["agent"]["name"] = "coder"
    client.put("/applications/audit/draft", json={"definition": draft}).raise_for_status()
    publish(client, "audit")
    assert client.delete("/applications/claims").status_code == 204
    assert client.delete(f"/agents/{AGENT}").status_code == 204

    refused = client.post(f"/applications/audit/versions/{first}/make-live")
    assert refused.status_code == 409 and refused.json()["error"]["code"] == "agent_version_missing"
