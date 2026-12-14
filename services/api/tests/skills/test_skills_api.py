"""Skills: draft, publish (frozen), next draft, diff and who uses each version."""

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.db


def test_skill_draft_publish_and_diff(client: TestClient) -> None:
    created = client.post("/skills", json={"name": "reader.extract", "body": "Read the page.\n"})
    assert created.status_code == 201 and created.json()["draft_version"] == 1
    assert client.post("/skills", json={"name": "reader.extract"}).json()["error"]["code"] == "name_taken"

    published = client.post("/skills/reader.extract/draft/publish", json={"note": "first"}).json()
    assert (published["version"], published["status"], published["note"]) == (1, "published", "first")
    again = client.post("/skills/reader.extract/draft/publish", json={})
    assert again.json()["error"]["code"] == "no_draft"

    draft = client.put("/skills/reader.extract/draft", json={"body": "Read the page.\nNote the author.\n"})
    assert draft.json()["version"] == 2 and draft.json()["status"] == "draft"
    versions = client.get("/skills/reader.extract/versions").json()
    assert [(v["version"], v["status"]) for v in versions] == [(2, "draft"), (1, "published")]

    diff = client.get("/skills/reader.extract/diff", params={"from": "1", "to": "draft"}).json()
    assert [(line["kind"], line["text"]) for line in diff["lines"]][-1] == ("added", "Note the author.")
    assert client.get("/skills/reader.extract/versions/9").status_code == 404
    listed = client.get("/skills").json()
    assert listed[0]["latest_version"] == 1 and listed[0]["draft_version"] == 2


def test_schema_check_validates_a_sample(client: TestClient) -> None:
    schema = {"type": "object", "required": ["page"], "properties": {"page": {"type": "integer"}}}
    ok = client.post("/schemas/validate", json={"json_schema": schema, "instance": {"page": 2}}).json()
    assert ok["valid"] and ok["schema_valid"]
    bad = client.post("/schemas/validate", json={"json_schema": schema, "instance": {"page": "2"}}).json()
    assert not bad["valid"] and bad["issues"][0]["path"] == "page"
    broken = client.post("/schemas/validate", json={"json_schema": {"type": 3}, "instance": {}}).json()
    assert not broken["schema_valid"]


def test_models_without_a_proxy(client: TestClient) -> None:
    body = client.get("/models").json()
    assert body["available"] is False and "LLM_MODE=fake" in body["reason"]
