"""Copying an application: drafted from its live version, or its draft; no versions, links or memory."""

import pytest

from services.api.tests.memory.support import AGENT

from .support import app_run, one_step, setup

pytestmark = pytest.mark.db


def test_copy_starts_from_the_live_version(client) -> None:
    setup(client)
    app_run(client, "claims", "case-1")
    live = client.get("/applications/claims/versions").json()[0]
    live = client.get(f"/applications/claims/versions/{live['version']}").json()["definition"]
    client.put("/applications/claims/draft", json={"definition": live | {"steps": []}}).raise_for_status()

    copied = client.post("/applications/claims/copy", json={"name": "claims_copy", "description": "Copy."})
    assert copied.status_code == 201, copied.json()
    view = copied.json()
    assert view["live_version"] is None and view["agents"] == [] and view["description"] == "Copy."
    draft = client.get("/applications/claims_copy/draft").json()
    assert draft["definition"]["steps"] == live["steps"] and draft["validation"]["problems"] == []
    assert client.get("/applications/claims_copy/versions").json() == []
    assert client.get(f"/applications/claims/agents/{AGENT}/memory").json() != []
    assert client.get(f"/applications/claims_copy/agents/{AGENT}/memory").json() == []


def test_copy_of_an_unpublished_application_takes_its_draft(client) -> None:
    setup(client)
    client.post("/applications", json={"name": "fresh", "description": "Old."}).raise_for_status()
    one_step(client, "fresh")
    assert client.post("/applications/fresh/copy", json={"name": "fresh_copy"}).status_code == 201
    copied = client.get("/applications/fresh_copy").json()
    assert copied["description"] == "Old." and copied["draft"]["steps"] == 1
    taken = client.post("/applications/fresh/copy", json={"name": "claims"})
    assert taken.status_code == 409 and taken.json()["error"]["code"] == "name_taken"
