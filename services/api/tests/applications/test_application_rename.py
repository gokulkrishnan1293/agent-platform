"""Renaming applications: the draft follows, versions keep their name, history stays, the old name is gone."""

import pytest

from services.api.tests.memory.support import AGENT

from .support import app_memory, app_run, final_answer, setup

pytestmark = pytest.mark.db


def test_rename_keeps_history_under_the_new_name(client) -> None:
    setup(client)
    child = app_run(client, "claims", "case-1")
    client.post("/applications/claims/feedback", json=final_answer("case-1")).raise_for_status()
    memory = app_memory(client, "claims")

    renamed = client.patch("/applications/claims", json={"name": "claims_v2"})
    assert renamed.status_code == 200 and renamed.json()["name"] == "claims_v2"
    assert client.get("/applications/claims").status_code == 404
    assert client.get("/applications/claims_v2/draft").json()["definition"]["name"] == "claims_v2"
    newest = client.get("/applications/claims_v2/versions").json()[0]["version"]
    published = client.get(f"/applications/claims_v2/versions/{newest}").json()
    assert published["definition"]["name"] == "claims"
    assert app_memory(client, "claims_v2") == memory
    assert client.get(f"/runs/{child['id']}").status_code == 200
    assert "claims_v2" in {a["name"] for a in client.get(f"/agents/{AGENT}").json()["applications"]}
    again = client.post("/applications/claims_v2/feedback", json=final_answer("case-1", revision=2))
    assert again.status_code == 202, again.json()


def test_rename_refuses_a_taken_name_and_takes_a_freed_one(client) -> None:
    setup(client)
    taken = client.patch("/applications/claims", json={"name": "audit"})
    assert taken.status_code == 409 and taken.json()["error"]["code"] == "name_taken"
    assert client.patch("/applications/claims", json={"name": "Bad Name"}).status_code == 422
    assert client.delete("/applications/audit").status_code == 204
    assert client.patch("/applications/claims", json={"name": "audit"}).status_code == 200
    assert client.patch("/applications/audit", json={"name": "audit"}).status_code == 200
