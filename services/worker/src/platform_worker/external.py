"""The comparators that reach outside the engine: `judge` (a model call) and `tool:<name>@<major>`."""

import asyncio
import json
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

import platform_tools
from platform_core.config import LlmMode, Settings
from platform_core.definitions.common import ComparatorOptions, ModelSettings
from platform_core.evaluation import Verdict
from platform_core.models import OktaTokenSource, make_chat_model
from platform_core.registry import Deadline, ToolContext, call_tool
from platform_core.storage import ObjectStore

JUDGE = (
    "You grade an agent's answer against the expected answer using the rubric. "
    "Call verdict with a score from 0 (wrong) to 1 (fully right) and a one-sentence reason."
)
VERDICT = {
    "type": "object",
    "properties": {"score": {"type": "number", "minimum": 0, "maximum": 1}, "reason": {"type": "string"}},
    "required": ["score", "reason"],
}


class External:
    def __init__(
        self, settings: Settings, tokens: OktaTokenSource, store: ObjectStore, model: dict[str, Any]
    ):
        self.settings, self.tokens, self.store = settings, tokens, store
        self.model = ModelSettings.model_validate(model)

    @staticmethod
    async def unavailable(name: str, options: ComparatorOptions, expected: Any, actual: Any) -> Verdict:
        return Verdict(0.0, "not scored")

    async def __call__(self, name: str, options: ComparatorOptions, expected: Any, actual: Any) -> Verdict:
        if name == "judge":
            return await self.judge(
                options.rubric or "Is the answer equivalent to the expected one?", expected, actual
            )
        return await self.tool(name.removeprefix("tool:"), expected, actual)

    async def judge(self, rubric: str, expected: Any, actual: Any) -> Verdict:
        if self.settings.llm_mode == LlmMode.FAKE:
            same = json.dumps(expected, sort_keys=True) == json.dumps(actual, sort_keys=True)
            return Verdict(1.0 if same else 0.0, "" if same else "offline judge: values differ")
        tool = {"type": "function", "function": dict(name="verdict", description="Grade", parameters=VERDICT)}
        messages = [
            SystemMessage(content=JUDGE),
            HumanMessage(content=json.dumps({"rubric": rubric, "expected": expected, "actual": actual})),
        ]
        chat = await asyncio.to_thread(
            make_chat_model, self.settings, self.tokens, self.model, [tool], messages
        )
        message = await chat.ainvoke(messages)
        calls = message.tool_calls if isinstance(message, AIMessage) else []
        if not calls:
            raise ValueError("The judge did not return a verdict")
        args = calls[0]["args"]
        return Verdict(float(args["score"]), str(args.get("reason", "")))

    async def tool(self, ref: str, expected: Any, actual: Any) -> Verdict:
        name, major = ref.split("@")
        matches = [t for t in platform_tools.load().all() if t.name == name and t.major == major]
        if not matches:
            raise ValueError(f"No tool {name}@{major} for scoring")
        context = ToolContext("scoring", self.store, Deadline.after(matches[-1].timeout_s))
        result = await call_tool(matches[-1], {"expected": expected, "actual": actual}, context)
        return Verdict(float(result.output["score"]), str(result.output.get("reason", "")))
