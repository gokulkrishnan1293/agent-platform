"""`for_each` in a workflow: the agent fan-out, with parts kept per step so parallel fan-outs don't mix."""

from typing import Any

from langgraph.types import Send

from platform_core.runtime.fanout import FanOut, Work


class WorkflowFanOut(FanOut):
    """Overrides keep LangGraph from reading the agent `State` channels off the base class's annotations."""

    def dispatch(self, state: dict[str, Any]) -> list[Send] | str:  # type: ignore[override]
        return super().dispatch(state)  # type: ignore[arg-type]

    async def run_item(self, state: Work) -> dict[str, Any]:  # type: ignore[override]
        result = await super().run_item(state)
        update: dict[str, Any] = {"parts": {self.step.id: result.get("parts", [])}}
        if result.get("errors"):
            update["errors"] = result["errors"]
        return update

    def collect(self, state: dict[str, Any]) -> dict[str, Any]:  # type: ignore[override]
        parts = sorted(state.get("parts", {}).get(self.step.id, []), key=lambda part: part["index"])
        return {"steps": {self.step.id: [part["value"] for part in parts]}, "parts": {self.step.id: None}}
