"""Renaming and deleting agents: history follows the id, names are freed, applications block both."""

import pytest

from scripts.playground_demo import seed
from services.api.tests.applications.support import setup
from services.api.tests.memory.support import AGENT, run

pytestmark = pytest.mark.db


def test_rename_keeps_versions_runs_and_memory(client) -> None:
    seed(client)
    ran = run(client, "Chest pain")
    renamed = client.patch(f"/agents/{AGENT}", json={"name": "coder"})
    assert renamed.status_code == 200, renamed.json()
    assert renamed.json()["latest_version"] == "1.0.0"
    assert client.get(f"/agents/{AGENT}").status_code == 404
    assert client.get("/agents/coder/draft").json()["definition"]["name"] == "coder"
    assert client.get(f"/runs/{ran['id']}").json()["status"] == "succeeded"
    assert client.get("/agents/coder/memory").json() != []
    taken = client.patch("/agents/coder", json={"name": "sample.reader"})
    assert taken.status_code == 409 and taken.json()["error"]["code"] == "name_taken"


def test_rename_and_delete_are_refused_while_applications_use_the_agent(client) -> None:
    setup(client)
    renamed = client.patch(f"/agents/{AGENT}", json={"name": "coder"})
    assert renamed.status_code == 409 and renamed.json()["error"]["code"] == "agent_in_use"
    deleted = client.delete(f"/agents/{AGENT}")
    assert deleted.status_code == 409
    assert deleted.json()["error"]["details"] == [{"application": "audit"}, {"application": "claims"}]

    for app in ("audit", "claims"):
        assert client.delete(f"/applications/{app}").status_code == 204
    assert client.delete(f"/agents/{AGENT}").status_code == 204


def test_delete_frees_the_name_and_keeps_runs(client) -> None:
    seed(client)
    ran = run(client, "Chest pain")
    assert client.delete(f"/agents/{AGENT}").status_code == 204
    assert client.get(f"/agents/{AGENT}").status_code == 404
    assert AGENT not in {a["name"] for a in client.get("/agents").json()}
    assert client.get(f"/runs/{ran['id']}").json()["status"] == "succeeded"

    again = client.post("/agents", json={"name": AGENT})
    assert again.status_code == 201 and again.json()["versions"] == 0
    assert client.get(f"/agents/{AGENT}/memory").json() == []
