"""Application test helpers: two applications using the sample coder, runs by case key, final answers."""

from scripts.playground_demo import seed
from services.api.tests.memory.support import AGENT, drain

MAPPER = {"name": "sample_final_to_findings", "version": "1"}
POLICY = {
    "key": "case_key",
    "window_days": 7,
    "mapper": MAPPER,
    "collections": {"findings": {"match": ["code"], "compare": {"evidence": "exact"}}},
}


def setup(client, policy: dict | None = POLICY) -> None:
    """`claims` runs the coder with `policy`; `audit` runs it with none. Both are one-step workflows."""
    seed(client)
    for name in ("claims", "audit"):
        client.post("/applications", json={"name": name}).raise_for_status()
    one_step(client, "claims", feedback_policy=policy)
    one_step(client, "audit")
    publish(client, "claims")
    publish(client, "audit")


def one_step(client, app: str, version: str = "1.0.0", **step_fields) -> dict:
    """Saves a draft that runs the coder alone, with its own contracts; returns the save's validation."""
    contracts = client.get(f"/agents/{AGENT}/versions/{version}").json()["definition"]
    fields = contracts["input_schema"].get("properties") or {}
    step = {"id": "code", "type": "agent", "agent": {"name": AGENT, "version": version}}
    step |= {"inputs": {name: f"$input.{name}" for name in fields}}
    step |= {key: value for key, value in step_fields.items() if value is not None}
    definition = {key: contracts[key] for key in ("input_schema", "output_schema")} | {"steps": [step]}
    saved = client.put(f"/applications/{app}/draft", json={"definition": definition})
    assert saved.status_code == 200, saved.json()
    return saved.json()["validation"]


def publish(client, app: str) -> dict:
    """Publishes the draft at the proposed version and makes it live."""
    proposed = client.get(f"/applications/{app}/draft/changes").json()["proposed_version"]
    published = client.post(f"/applications/{app}/draft/publish", json={"version": proposed, "ungated": True})
    assert published.status_code == 201, published.json()
    return published.json()


def app_run(client, app: str, case_key: str, text: str = "Chest pain") -> dict:
    """Runs the application's workflow and returns its first child run: the coder's run."""
    body = {"case_key": case_key, "input": {"pages": [{"page": 1, "text": text}]}}
    sent = client.post(f"/applications/{app}/runs", json=body)
    assert sent.status_code == 202, sent.json()
    drain(client)
    workflow = client.get(f"/runs/{sent.json()['run_id']}").json()
    assert workflow["status"] == "succeeded", workflow
    return client.get(f"/runs/{workflow['children'][0]['run_id']}").json()


def final_answer(case_key: str, quote: str = "page 1 quote", revision: int = 1) -> dict:
    answer = {"case": case_key, "final_codes": [{"code": "sample", "quote": quote}], "decision": "uphold"}
    return {"agent": AGENT, "case_key": case_key, "revision": revision, "final_answer": answer}


def app_memory(client, app: str, **filters) -> list[dict]:
    return client.get(f"/applications/{app}/agents/{AGENT}/memory", params=filters).json()
