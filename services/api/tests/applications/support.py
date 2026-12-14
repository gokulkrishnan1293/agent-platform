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
    """`claims` links the coder with `policy`; `audit` links it with none."""
    seed(client)
    for name in ("claims", "audit"):
        client.post("/applications", json={"name": name}).raise_for_status()
    link = {"version": "1.0.0", "feedback_policy": policy} if policy else {"version": "1.0.0"}
    client.put(f"/applications/claims/agents/{AGENT}", json=link).raise_for_status()
    client.put(f"/applications/audit/agents/{AGENT}", json={"version": "1.0.0"}).raise_for_status()


def app_run(client, app: str, case_key: str, text: str = "Chest pain") -> dict:
    body = {"agent": AGENT, "case_key": case_key, "input": {"pages": [{"page": 1, "text": text}]}}
    sent = client.post(f"/applications/{app}/runs", json=body)
    assert sent.status_code == 202, sent.json()
    drain(client)
    return client.get(f"/runs/{sent.json()['run_id']}").json()


def final_answer(case_key: str, quote: str = "page 1 quote", revision: int = 1) -> dict:
    answer = {"case": case_key, "final_codes": [{"code": "sample", "quote": quote}], "decision": "uphold"}
    return {"agent": AGENT, "case_key": case_key, "revision": revision, "final_answer": answer}


def app_memory(client, app: str, **filters) -> list[dict]:
    return client.get(f"/applications/{app}/agents/{AGENT}/memory", params=filters).json()
