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


def reply(messages: list[BaseMessage], tools: list[dict[str, Any]]) -> AIMessage:
    values = json.loads(str(messages[1].content))
    cited = re.findall(r"^- \[(mem_\w+)\]", str(messages[0].content), re.MULTILINE)
    if cited:
        values["memory_used"] = cited
    for value in list(values.values()):
        if isinstance(value, dict):
            values.update(value)
    for message in messages:
        if isinstance(message, ToolMessage):
            result = json.loads(str(message.content))
            if isinstance(result, dict):
                values.update(result)
    chosen = tools[-1]["function"]
    if len(messages) == 2:
        for tool in tools[:-1]:
            fn = tool["function"]
            if all(key in values for key in fn["parameters"].get("required", [])):
                chosen = fn
                break
    args = sample(chosen["parameters"], values)
    name = chosen["name"]
    return AIMessage(
        content=f"Offline simulation · {name}",
        tool_calls=[{"name": name, "args": args, "id": f"call_{len(messages)}", "type": "tool_call"}],
    )
