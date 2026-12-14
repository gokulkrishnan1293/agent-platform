"""The slice 3 check through the API: a tool step and an agent step, built, validated and published."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.db

BLOB = {"type": "object", "required": ["blob_id", "sha256"], "properties": {"blob_id": {"type": "string"}}}


def _definition(page_ref: str) -> dict[str, Any]:
    return {
        "description": "Reads every page.",
        "input_schema": {"type": "object", "required": ["document"], "properties": {"document": BLOB}},
        "output_schema": {"type": "object"},
        "model": {"name": "any-model", "temperature": 0},
        "steps": [
            {"id": "split", "type": "tool", "tool": {"name": "split_document", "version": "1"},
             "inputs": {"document": "$input.document"}},
            {"id": "read_pages", "type": "agent", "skill": {"name": "reader.extract", "version": 1},
             "tools": [{"name": "read_page", "version": "1"}],
             "output_schema": {"type": "object", "properties": {"page_type": {"type": "string"}}},
             "inputs": {"page": page_ref, "document_id": "$steps.split.document_id"},
             "for_each": "$steps.split.pages"},
        ],
    }  # fmt: skip


def test_build_validate_and_publish(client: TestClient) -> None:
    client.post("/skills", json={"name": "reader.extract", "body": "Read the page."})
    client.post("/skills/reader.extract/draft/publish", json={})
    created = client.post("/agents", json={"name": "reader", "description": "Reads."})
    assert created.status_code == 201 and created.json()["draft_errors"] == 1  # no steps yet
    assert client.post("/agents", json={"name": "reader"}).status_code == 409

    bad = client.put("/agents/reader/draft", json={"definition": _definition("$steps.nope")}).json()
    [problem] = bad["validation"]["problems"]
    assert (problem["step"], problem["field"], problem["code"]) == (
        "read_pages",
        "inputs.page",
        "bad_reference",
    )
    refused = client.post("/agents/reader/draft/publish", json={"version": "0.1.0"})
    assert refused.status_code == 409 and refused.json()["error"]["code"] == "publish_refused"

    good = client.put("/agents/reader/draft", json={"definition": _definition("$item")}).json()
    assert good["validation"]["problems"] == []
    assert {"ref": "$item.page", "type": "integer"} in good["validation"]["references"]["read_pages"]
    preview = client.get("/agents/reader/draft/changes").json()
    assert preview["proposed_version"] == "0.1.0" and preview["blocking"] == []

    ungated = client.post("/agents/reader/draft/publish", json={"version": "0.1.0"}).json()
    assert ungated["error"]["details"][0]["code"] == "ungated"
    body = {"version": "0.1.0", "note": "first", "ungated": True}
    published = client.post("/agents/reader/draft/publish", json=body)
    assert published.status_code == 201 and published.json()["gate_eval_run_id"] is None
    assert published.json()["definition"]["steps"][0]["tool"]["version"] == "1.0.0"
    catalog = {row["name"]: row for row in client.get("/tools").json()}
    assert catalog["split_document"]["agents_using"] == 1
    skill = client.get("/skills/reader.extract/versions/1").json()
    assert skill["used_by"] == ["reader@0.1.0", "reader@draft"]

    agent = client.get("/agents/reader").json()
    assert agent["latest_version"] == "0.1.0" and agent["published"][0]["note"] == "first"
    again = client.post("/agents/reader/draft/publish", json={"version": "0.1.0", "ungated": True}).json()
    assert again["error"]["details"][0]["code"] == "bad_version"
    assert client.get("/agents/reader/draft/changes").json()["proposed_version"] == "0.2.0"


def test_draft_from_version_and_deprecate(client: TestClient) -> None:
    client.post("/agents", json={"name": "splitter"})
    definition = _definition("$item")
    definition["steps"] = definition["steps"][:1]
    client.put("/agents/splitter/draft", json={"definition": definition})
    client.post("/agents/splitter/draft/publish", json={"version": "1.0.0", "ungated": True})
    client.put("/agents/splitter/draft", json={"definition": definition | {"steps": []}})
    restored = client.post("/agents/splitter/draft/from-version", json={"version": "1.0.0"}).json()
    assert restored["definition"]["version"] == "draft" and len(restored["definition"]["steps"]) == 1
    assert client.post("/agents/splitter/versions/1.0.0/deprecate").json()["status"] == "deprecated"
    assert client.get("/agents/splitter/versions/2.0.0").status_code == 404
