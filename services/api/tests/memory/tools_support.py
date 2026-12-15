"""Memory tools test helpers: publish the sample coder with memory tools, and read a run's memory events."""

from .support import AGENT, drain

TOOLS = {"recall_tool": {"enabled": True}, "remember_tool": {"enabled": True}}


def publish_with_tools(client, version: str = "1.1.0", **memory) -> str:
    """The sample coder with both memory tools on (or as `memory` says); returns the version."""
    draft = client.get(f"/agents/{AGENT}/draft").raise_for_status().json()
    definition = draft["definition"] | {"memory": TOOLS | memory}
    client.put(f"/agents/{AGENT}/draft", json={"definition": definition}).raise_for_status()
    publish = {"version": version, "ungated": True}
    client.post(f"/agents/{AGENT}/draft/publish", json=publish).raise_for_status()
    return version


def run_version(client, version: str, text: str, memory_mode: str = "on") -> dict:
    body = {"agent": AGENT, "version": version, "memory_mode": memory_mode}
    body["input"] = {"pages": [{"page": 1, "text": text}]}
    rid = client.post("/runs", json=body).raise_for_status().json()["run_id"]
    drain(client)
    done = client.get(f"/runs/{rid}").json()
    assert done["status"] == "succeeded", done.get("error")
    return done


def memory_events(client, run_id: str, kind: str, source: str) -> list[dict]:
    events = client.get(f"/runs/{run_id}/events?after=0").json()
    return [e["data"] for e in events if e["kind"] == kind and e["data"].get("source") == source]


def written(client, run_id: str) -> dict:
    """The run's one `remember` result."""
    (data,) = memory_events(client, run_id, "memory_write", "remember")
    return data
