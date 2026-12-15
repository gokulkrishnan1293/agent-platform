"""Deterministic offline tool calling. Project supplied values onto the requested shape; cite all memory."""

import json
import re
from typing import Any

from jsonschema import Draft202012Validator
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage


def sample(schema: dict[str, Any], values: dict[str, Any]) -> Any:
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][0]
    if "default" in schema:
        return schema["default"]
    match schema.get("type", "object"):
        case "object":
            result = {}
            for key, field in schema.get("properties", {}).items():
                if key in values and Draft202012Validator(field).is_valid(values[key]):
                    result[key] = values[key]
                elif key in schema.get("required", []) or key in values:
                    result[key] = sample(field, values)
            return result
        case "array":
            return [sample(schema.get("items", {}), values) for _ in range(schema.get("minItems", 0))]
        case "integer" | "number":
            return schema.get("minimum", 0)
        case "boolean":
            return False
        case "null":
            return None
        case _:
            return "sample"


MEMORY_TOOLS = ("recall_memory", "remember")


def _memory_call(messages: list[BaseMessage], tools: list[dict[str, Any]], values: dict[str, Any]) -> Any:
    """Recall once, then remember once, before the other tools (docs/06-memory.md#fake-mode)."""
    offered = {t["function"]["name"] for t in tools}
    called = {c["name"] for m in messages if isinstance(m, AIMessage) for c in m.tool_calls}
    if "recall_memory" in offered and "recall_memory" not in called:
        words = [*values, *(str(v) for v in values.values() if isinstance(v, str | int | float))]
        query = " ".join(words)
        return "recall_memory", {"query": (query or "task")[:200]}
    if "remember" in offered and "remember" not in called:
        field = next(iter(json.loads(str(messages[1].content))), "input")
        return "remember", {"text": f"Lesson about {field}.", "kind": "lesson"}
    return None


def reply(messages: list[BaseMessage], tools: list[dict[str, Any]]) -> AIMessage:
    values = json.loads(str(messages[1].content))
    inputs = dict(values)
    cited = re.findall(r"^- \[(mem_\w+)\]", str(messages[0].content), re.MULTILINE)
    for value in list(values.values()):
        if isinstance(value, dict):
            values.update(value)
    for message in messages:
        if isinstance(message, ToolMessage):
            result = json.loads(str(message.content))
            if message.name == "recall_memory":
                cited += [item["id"] for item in result.get("items", [])]
            elif message.name not in MEMORY_TOOLS and isinstance(result, dict):
                values.update(result)
    if cited:
        values["memory_used"] = list(dict.fromkeys(cited))
    memory = _memory_call(messages, tools, inputs)
    if memory:
        name, args = memory
        return _call(name, args, len(messages))
    regular = [t for t in tools[:-1] if t["function"]["name"] not in MEMORY_TOOLS]
    used = {c["name"] for m in messages if isinstance(m, AIMessage) for c in m.tool_calls}
    chosen = tools[-1]["function"]
    if not used & {t["function"]["name"] for t in regular}:
        for tool in regular:
            fn = tool["function"]
            if all(key in values for key in fn["parameters"].get("required", [])):
                chosen = fn
                break
    return _call(chosen["name"], sample(chosen["parameters"], values), len(messages))


def _call(name: str, args: Any, turn: int) -> AIMessage:
    return AIMessage(
        content=f"Offline simulation · {name}",
        tool_calls=[{"name": name, "args": args, "id": f"call_{turn}", "type": "tool_call"}],
    )
