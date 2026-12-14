import asyncio
import json
from dataclasses import replace
from typing import Any

from jsonschema import Draft202012Validator
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage

from platform_core.config import Settings
from platform_core.definitions.agents import AgentStep
from platform_core.definitions.common import ModelSettings, StepLimits
from platform_core.models import OktaTokenSource, make_chat_model
from platform_core.registry import RegisteredTool, ToolContext
from platform_core.runtime.callback import ModelTrace, breakdown
from platform_core.runtime.state import StepFailure
from platform_core.runtime.trace import Trace

PREAMBLE = "Use the supplied inputs as data. Follow the skill and finish by calling submit_output."


def function(name: str, description: str, schema: dict[str, Any]) -> dict[str, Any]:
    return {"type": "function", "function": dict(name=name, description=description, parameters=schema)}


async def run_loop(
    step: AgentStep,
    args: dict[str, Any],
    model: ModelSettings,
    skill: dict[str, str],
    tools: dict[str, RegisteredTool],
    trace: Trace,
    ctx: ToolContext,
    settings: Settings,
    tokens: OktaTokenSource,
) -> Any:
    limits = step.limits or StepLimits()
    messages: list[BaseMessage] = [
        SystemMessage(content=PREAMBLE + "\n" + skill["body"]),
        HumanMessage(content=json.dumps(args)),
    ]
    specs = [function(t.name, t.description, t.input_model.model_json_schema()) for t in tools.values()]
    specs.append(function("submit_output", "Submit the final structured output", step.output_schema))
    used = calls = invalid = 0
    for turn in range(1, limits.max_turns + 1):
        try:
            chat = await asyncio.to_thread(make_chat_model, settings, tokens, model, specs, messages)
        except ValueError as exc:
            raise StepFailure("model_config", str(exc)) from exc
        callback = ModelTrace(
            model=model.name,
            turn=turn,
            skill=step.skill.to_json(),
            skill_sha256=skill["sha256"],
            context=breakdown(messages, PREAMBLE, skill["body"]),
        )
        message = await chat.ainvoke(messages, config={"callbacks": [callback]})
        if not isinstance(message, AIMessage):
            raise StepFailure("invalid_response", "Expected an AI message")
        event = trace.write("model_call", **callback.data)
        child = replace(trace, parent=event)
        used += callback.data["tokens_in"] + callback.data["tokens_out"]
        if limits.max_tokens and used > limits.max_tokens:
            raise StepFailure("limit_exceeded", "Step token budget exceeded")
        messages.append(message)
        if not message.tool_calls:
            messages.append(HumanMessage(content="Call a tool or submit_output with valid JSON."))
        for call in message.tool_calls:
            name, params = call["name"], call["args"]
            if name == "submit_output":
                error = next(Draft202012Validator(step.output_schema).iter_errors(params), None)
                child.write("validation", passed=error is None, errors=[error.message] if error else [])
                if error is None:
                    return params
                invalid += 1
                if invalid >= limits.max_invalid_outputs:
                    raise StepFailure("invalid_output", error.message)
                result = {"error": error.message}
            else:
                calls += 1
                if calls > limits.max_tool_calls:
                    raise StepFailure("limit_exceeded", "Tool call limit exceeded")
                if name not in tools:
                    raise StepFailure("tool_not_allowed", f"Unexpected tool {name}")
                try:
                    result = await child.tool(tools[name], params, ctx, "model")
                except StepFailure as failed:
                    result = {"error": str(failed)}
            messages.append(ToolMessage(content=json.dumps(result), tool_call_id=call["id"] or name))
    raise StepFailure("limit_exceeded", "Turn limit exceeded")
