"""Agent versions for application tests: a reader whose output feeds a coder and an auditor."""

from dataclasses import dataclass, field
from typing import Any

from platform_core.authoring.applications import AgentVersionInfo

from .catalog_fake import BLOB, FakeCatalog

DOC_ID = {"type": "object", "required": ["document_id"], "properties": {"document_id": {"type": "string"}}}
FINDINGS = {
    "type": "object",
    "properties": {"findings": {"type": "array", "items": {"type": "object"}}},
    "x-item-collections": {"findings": {"path": "findings", "label": "code"}},
}
AGENTS = {
    ("reader", "1.0.0"): ({"type": "object", "properties": {"document": BLOB}}, DOC_ID, "split"),
    ("coder", "1.0.0"): (DOC_ID, FINDINGS, "find"),
    ("coder", "0.9.0"): (DOC_ID, FINDINGS, "find"),
    ("auditor", "2.0.0"): (DOC_ID, {"type": "object", "properties": {"notes": {"type": "string"}}}, "audit"),
}


@dataclass
class FakeApplicationCatalog(FakeCatalog):
    deprecated: set[tuple[str, str]] = field(default_factory=lambda: {("coder", "0.9.0")})

    def agent_version(self, name: str, version: str) -> AgentVersionInfo | None:
        found = AGENTS.get((name, version))
        if found is None:
            return None
        inputs, outputs, step = found
        status = "deprecated" if (name, version) in self.deprecated else "published"
        definition = {"input_schema": inputs, "output_schema": outputs, "steps": [{"id": step}]}
        return AgentVersionInfo(name, version, status, definition)


def agent_step(step_id: str, name: str, version: str, **fields: Any) -> dict[str, Any]:
    return {"id": step_id, "type": "agent", "agent": {"name": name, "version": version}} | fields


def appeal(**changes: Any) -> dict[str, Any]:
    """A valid workflow: read, then code and audit in parallel, joined by the output mapping."""
    definition: dict[str, Any] = {
        "name": "appeal",
        "version": "draft",
        "input_schema": {"type": "object", "required": ["document"], "properties": {"document": BLOB}},
        "output_schema": {"type": "object", "required": ["findings"],
                          "properties": {"findings": {"type": "array"}, "notes": {"type": "string"}}},
        "steps": [
            agent_step("read", "reader", "1.0.0", inputs={"document": "$input.document"}),
            agent_step("code", "coder", "1.0.0", after=["read"],
                       inputs={"document_id": "$steps.read.document_id"}),
            agent_step("audit", "auditor", "2.0.0", after=["read"],
                       inputs={"document_id": "$steps.read.document_id"}),
        ],
        "output": {"findings": "$steps.code.findings", "notes": "$steps.audit.notes"},
    }  # fmt: skip
    return definition | changes
