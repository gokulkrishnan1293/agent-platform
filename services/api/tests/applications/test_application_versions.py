"""Application drafts and versions: build the workflow in the draft, publish ungated, make live, roll back."""

import pytest

from scripts.playground_demo import seed
from services.api.tests.memory.support import AGENT

from .support import app_run, one_step, publish

pytestmark = pytest.mark.db

READER = "sample.reader"
DOCUMENT = {"type": "object", "properties": {"blob_id": {"type": "string"}, "sha256": {"type": "string"}}}
WORKFLOW = {
    "input_schema": {"type": "object", "required": ["document"], "properties": {"document": DOCUMENT}},
    "output_schema": {"type": "object", "properties": {"findings": {"type": "array"}}},
    "steps": [
        {
            "id": "read",
            "type": "agent",
            "agent": {"name": READER, "version": "1.0.0"},
            "inputs": {"document": "$input.document"},
        },
        {
            "id": "code",
            "type": "agent",
            "agent": {"name": AGENT, "version": "1.0.0"},
            "inputs": {"pages": "$steps.read.pages"},
        },
    ],
}


def _created(client) -> None:
    seed(client)
    client.post("/applications", json={"name": "claims", "description": "Claims"}).raise_for_status()


def test_a_new_application_has_an_empty_draft_and_runs_nothing_until_published(client):
    _created(client)
    view = client.get("/applications/claims").json()
    assert view["live_version"] is None and view["draft"]["unpublished_changes"] is True
    empty = client.get("/applications/claims/draft").json()
    assert {p["code"] for p in empty["validation"]["problems"]} == {"no_steps"}
    sent = client.post("/applications/claims/runs", json={"case_key": "C-1", "input": {}})
    assert sent.status_code == 409 and sent.json()["error"]["code"] == "no_live_version"
    assert one_step(client, "claims")["problems"] == []
    changes = client.get("/applications/claims/draft/changes").json()
    assert changes["proposed_version"] == "0.1.0" and changes["agents"] == [f"{AGENT}: added at 1.0.0"]
    refused = client.post("/applications/claims/draft/publish", json={"version": "0.1.0"})
    assert refused.status_code == 409 and refused.json()["error"]["details"][0]["code"] == "ungated"
    assert publish(client, "claims")["live"] is True
    assert client.get("/applications/claims").json()["agents"][0]["pinned_version"] == "1.0.0"
    assert app_run(client, "claims", "C-1")["status"] == "succeeded"
    other = client.post("/applications/claims/runs", json={"case_key": "C-2", "input": {"pages": 1}})
    assert other.status_code == 422 and other.json()["error"]["code"] == "invalid_input"


def test_a_workflow_draft_is_validated_and_published_when_clean(client):
    _created(client)
    broken = dict(WORKFLOW, steps=[dict(WORKFLOW["steps"][0], inputs={}), WORKFLOW["steps"][1]])
    saved = client.put("/applications/claims/draft", json={"definition": broken}).json()
    assert ("missing_input", "read") in {(p["code"], p["step"]) for p in saved["validation"]["problems"]}
    blocked = client.post("/applications/claims/draft/publish", json={"version": "0.1.0", "ungated": True})
    assert blocked.status_code == 409
    saved = client.put("/applications/claims/draft", json={"definition": WORKFLOW}).json()
    assert saved["validation"]["problems"] == [] and saved["definition"]["name"] == "claims"
    offered = {o["ref"] for o in saved["validation"]["references"]["code"]}
    assert "$steps.read.pages" in offered
    published = publish(client, "claims")
    assert published["definition"]["steps"][1]["agent"] == {"name": AGENT, "version": "1.0.0"}
    linked = {a["agent"] for a in client.get("/applications/claims").json()["agents"]}
    assert linked == {AGENT, READER}


def test_making_an_older_version_live_rolls_the_pins_back(client):
    _created(client)
    one_step(client, "claims")
    publish(client, "claims")
    one_step(client, "claims", memory_mode="off")
    assert publish(client, "claims")["version"] == "0.2.0"
    assert app_run(client, "claims", "C-1")["memory_mode"] == "off"
    rolled = client.post("/applications/claims/versions/0.1.0/make-live").json()
    assert rolled["live"] is True
    assert app_run(client, "claims", "C-2")["memory_mode"] == "on"
    versions = client.get("/applications/claims/versions").json()
    assert [(v["version"], v["live"]) for v in versions] == [("0.2.0", False), ("0.1.0", True)]
    assert client.get("/applications/claims/draft/changes").json()["proposed_version"] == "0.3.0"
    restored = client.post("/applications/claims/draft/from-version", json={"version": "0.1.0"}).json()
    assert restored["definition"]["steps"][0].get("memory_mode", "on") == "on"
    assert client.get("/applications/claims/draft/changes").json()["same_as_live"] is True
    assert client.post("/applications/claims/versions/9.9.9/make-live").status_code == 404
