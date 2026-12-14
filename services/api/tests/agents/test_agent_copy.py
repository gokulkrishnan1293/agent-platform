"""Copying an agent: drafted from its newest version, or its draft; no eval gate, versions or memory."""

import pytest

from scripts.playground_demo import seed

pytestmark = pytest.mark.db

CODER = "sample.coder"


def _draft(client, name: str) -> dict:
    return client.get(f"/agents/{name}/draft").json()["definition"]


def test_copy_starts_from_the_newest_version(client) -> None:
    seed(client)
    version = client.get(f"/agents/{CODER}/versions/1.0.0").json()["definition"]
    changed = _draft(client, CODER) | {"steps": []}
    client.put(f"/agents/{CODER}/draft", json={"definition": changed}).raise_for_status()

    copied = client.post(f"/agents/{CODER}/copy", json={"name": "coder.copy"})
    assert copied.status_code == 201, copied.json()
    assert copied.json()["versions"] == 0 and copied.json()["latest_version"] is None
    draft = _draft(client, "coder.copy")
    assert (draft["name"], draft["version"]) == ("coder.copy", "draft")
    assert draft["steps"] == version["steps"] and draft["model"] == version["model"]
    assert draft["description"] == version["description"] == copied.json()["description"]
    assert client.get("/agents/coder.copy/memory").json() == []


def test_copy_of_an_unpublished_agent_takes_its_draft_without_the_gate(client) -> None:
    client.post("/agents", json={"name": "fresh", "description": "Old."}).raise_for_status()
    gated = _draft(client, "fresh") | {"eval_gate": {"eval_set": "gold"}}
    client.put("/agents/fresh/draft", json={"definition": gated}).raise_for_status()

    body = {"name": "fresh.copy", "description": "New."}
    assert client.post("/agents/fresh/copy", json=body).status_code == 201
    draft = _draft(client, "fresh.copy")
    assert "eval_gate" not in draft and draft["description"] == "New."
    assert "eval_gate" in _draft(client, "fresh")


def test_copy_refuses_a_taken_name_and_an_unknown_source(client) -> None:
    client.post("/agents", json={"name": "one"}).raise_for_status()
    taken = client.post("/agents/one/copy", json={"name": "one"})
    assert taken.status_code == 409 and taken.json()["error"]["code"] == "name_taken"
    missing = client.post("/agents/nope/copy", json={"name": "two"})
    assert missing.status_code == 404
