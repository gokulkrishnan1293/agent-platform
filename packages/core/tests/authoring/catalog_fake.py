"""A registry for authoring tests: two document tools, one skill and a model list."""

from dataclasses import dataclass, field
from typing import Any, Literal

from platform_core.authoring.validation import ToolInfo, resolve_tool_version

BLOB = {"type": "object", "required": ["blob_id", "sha256"], "properties": {"blob_id": {"type": "string"}}}
PAGE = {"type": "object", "properties": {"page": {"type": "integer"}, "text": {"type": "string"}}}
TOOLS = {
    ("split_document", "1.0.0"): (
        {"type": "object", "required": ["document"], "properties": {"document": BLOB}},
        {
            "type": "object",
            "properties": {"document_id": {"type": "string"}, "pages": {"type": "array", "items": PAGE}},
        },
    ),
    ("read_page", "1.0.0"): (
        {
            "type": "object",
            "required": ["document_id", "page"],
            "properties": {"document_id": {"type": "string"}, "page": {"type": "integer", "minimum": 1}},
        },
        {"type": "object", "properties": {"text": {"type": "string"}}},
    ),
}


@dataclass
class FakeCatalog:
    listed: list[str] | None = field(default_factory=lambda: ["model-a"])
    skills: set[tuple[str, Any]] = field(
        default_factory=lambda: {("reader.extract", 1), ("reader.extract", "draft")}
    )

    def tool(self, name: str, version: str) -> ToolInfo | None:
        exact = resolve_tool_version(version, [(v, "active") for n, v in TOOLS if n == name])
        if exact is None:
            return None
        inputs, outputs = TOOLS[(name, exact)]
        return ToolInfo(name, exact, "active", inputs, outputs)

    def skill_version_exists(self, name: str, version: int | Literal["draft"]) -> bool:
        return (name, version) in self.skills

    def models(self) -> list[str] | None:
        return self.listed


def reader(**changes: Any) -> dict[str, Any]:
    """A valid two-step draft: split the document, then read each page with an agent step."""
    definition: dict[str, Any] = {
        "name": "reader",
        "version": "draft",
        "input_schema": {"type": "object", "required": ["document"], "properties": {"document": BLOB}},
        "output_schema": {"type": "object", "properties": {"pages": {"type": "array"}}},
        "model": {"name": "model-a"},
        "steps": [
            {"id": "split", "type": "tool", "tool": {"name": "split_document", "version": "1"},
             "inputs": {"document": "$input.document"}},
            {"id": "read_pages", "type": "agent", "skill": {"name": "reader.extract", "version": 1},
             "tools": [{"name": "read_page", "version": "1"}],
             "output_schema": {"type": "object", "properties": {"page_type": {"type": "string"}}},
             "inputs": {"page": "$item", "document_id": "$steps.split.document_id"},
             "for_each": "$steps.split.pages"},
        ],
    }  # fmt: skip
    return definition | changes
