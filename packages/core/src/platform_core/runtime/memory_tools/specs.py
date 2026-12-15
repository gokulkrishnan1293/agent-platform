"""The memory tools as the model sees them: definitions and the preamble paragraph (docs/06-memory.md)."""

from typing import Any

RECALL = "recall_memory"
REMEMBER = "remember"
NAMES = frozenset({RECALL, REMEMBER})

RECALL_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["query"],
    "additionalProperties": False,
    "properties": {
        "query": {"type": "string", "minLength": 1, "maxLength": 200},
        "kinds": {
            "type": "array",
            "items": {"enum": ["lesson", "fact", "correction"]},
            "uniqueItems": True,
        },
    },
}

REMEMBER_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["text", "kind"],
    "additionalProperties": False,
    "properties": {
        "text": {"type": "string", "minLength": 1, "maxLength": 300},
        "kind": {"enum": ["lesson", "fact"]},
        "same_as": {"type": "string", "description": "Id of a memory item that says the same thing."},
    },
}

RECALL_DESCRIPTION = (
    "Search what you have learned on earlier tasks of this kind: lessons, facts and reviewers' corrections. "
    "Use it before deciding something unfamiliar or ambiguous."
)
REMEMBER_DESCRIPTION = (
    "Save a lesson (how to work) or a fact (something true about the domain or a source) that would help on "
    "other tasks. State it as a general rule. Never include names, numbers or other details of this record."
)

SEARCH_HINT = (
    "You can search memory with recall_memory. Items marked candidate are unverified. "
    "For each output item you based on a memory item, list its id in that item's memory_used."
)
SAVE_HINT = (
    "When you work out a rule that would help on other tasks and the skill does not already say it, save it "
    "with remember, stated generally, without details of this record. "
    "If memory already holds it, it is counted."
)


def tool_section(search: bool, save: bool) -> str:
    """Appended to the step's memory section when memory tools are offered."""
    hints = [hint for hint, on in ((SEARCH_HINT, search), (SAVE_HINT, save)) if on]
    return "\n".join(["", "## Memory tools", *hints]) if hints else ""
