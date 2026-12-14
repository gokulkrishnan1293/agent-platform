"""Two workflow drafts for the run tests: parallel steps meeting in the output, and a for_each agent step."""

from services.api.tests.memory.support import AGENT

from .support import MAPPER

PAGES = [{"page": 1, "text": "Chest pain"}]
ARRAY = {"type": "array"}
PAGES_SCHEMA = {"type": "array", "items": {"type": "object"}}
CODES = {"type": "array", "items": {"type": "object"}}
PARALLEL = {
    "input_schema": {"type": "object", "properties": {"pages": PAGES_SCHEMA, "final_codes": CODES}},
    "output_schema": {"type": "object", "properties": {"coded": ARRAY, "mapped": ARRAY}},
    "steps": [
        {
            "id": "code",
            "type": "agent",
            "agent": {"name": AGENT, "version": "1.0.0"},
            "after": [],
            "inputs": {"pages": "$input.pages"},
        },
        {
            "id": "map",
            "type": "tool",
            "tool": MAPPER,
            "after": [],
            "inputs": {"final_codes": "$input.final_codes"},
        },
    ],
    "output": {"coded": "$steps.code.findings", "mapped": "$steps.map.findings"},
}
CASES = {"type": "array", "items": {"type": "object", "properties": {"pages": PAGES_SCHEMA}}}
BATCH = {
    "input_schema": {"type": "object", "properties": {"cases": CASES}},
    "output_schema": {"type": "object", "properties": {"results": ARRAY}},
    "steps": [
        {
            "id": "code",
            "type": "agent",
            "agent": {"name": AGENT, "version": "1.0.0"},
            "for_each": "$input.cases",
            "inputs": {"pages": "$item.pages"},
        }
    ],
    "output": {"results": "$steps.code"},
}
