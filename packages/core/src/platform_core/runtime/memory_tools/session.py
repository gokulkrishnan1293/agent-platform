"""One agent step's use of the memory tools: caps, ids already given to it, and their events."""

from typing import Any

from jsonschema import Draft202012Validator

from platform_core.runtime.loop_tools import function
from platform_core.runtime.memory_tools.access import MemoryAccess
from platform_core.runtime.memory_tools.specs import (
    RECALL,
    RECALL_DESCRIPTION,
    RECALL_SCHEMA,
    REMEMBER,
    REMEMBER_DESCRIPTION,
    REMEMBER_SCHEMA,
)
from platform_core.runtime.trace import Trace

KINDS = ["lesson", "fact", "correction"]
SHOWN = ("id", "kind", "text", "status", "case_count")


class MemorySession:
    """Made per step, and per element of a `for_each` step, so the caps apply there."""

    def __init__(self, access: MemoryAccess, given: list[str]) -> None:
        self.access = access
        self.given = list(dict.fromkeys(given))
        self.searches = self.saves = 0

    def specs(self) -> list[dict[str, Any]]:
        specs = []
        if self.access.search:
            specs.append(function(RECALL, RECALL_DESCRIPTION, RECALL_SCHEMA))
        if self.access.save:
            specs.append(function(REMEMBER, REMEMBER_DESCRIPTION, REMEMBER_SCHEMA))
        return specs

    def handles(self, name: str) -> bool:
        return (name == RECALL and self.access.search is not None) or (
            name == REMEMBER and self.access.save is not None
        )

    async def call(self, name: str, params: dict[str, Any], trace: Trace) -> dict[str, Any]:
        schema = RECALL_SCHEMA if name == RECALL else REMEMBER_SCHEMA
        error = next(Draft202012Validator(schema).iter_errors(params), None)
        if error is not None:
            return {"error": error.message}
        if name == RECALL:
            return await self._recall(params, trace)
        return await self._remember(params, trace)

    async def _recall(self, params: dict[str, Any], trace: Trace) -> dict[str, Any]:
        cap = self.access.recall_tool.max_calls
        if self.searches >= cap or self.access.search is None:
            return {"error": f"recall_memory limit reached ({cap} per step)"}
        self.searches += 1
        query = params["query"]
        found = await self.access.search(query, params.get("kinds") or KINDS, self.given)
        found = found[: self.access.recall_tool.max_items]
        ranked = [
            dict(memory_id=item["id"], kind=item["kind"], rank=i, score=item.get("score"))
            for i, item in enumerate(found, start=1)
        ]
        trace.write("memory_read", scope=self.access.scope, source=RECALL, query=query, items=ranked)
        self.given.extend(item["id"] for item in found)
        return {"items": [{k: item.get(k) for k in SHOWN} for item in found]}

    async def _remember(self, params: dict[str, Any], trace: Trace) -> dict[str, Any]:
        if self.saves >= self.access.remember_tool.max_writes or self.access.save is None:
            outcome: dict[str, Any] = dict(result="rejected", reason="limit_reached")
        else:
            self.saves += 1
            outcome = await self.access.save(
                params["text"], params["kind"], params.get("same_as"), trace.step
            )
        memory_id = outcome.get("memory_id")
        items = [dict(memory_id=memory_id, kind=outcome.get("kind"))] if memory_id else []
        extra = {k: outcome[k] for k in ("reason", "matched_by", "similarity") if outcome.get(k) is not None}
        if outcome.get("reason") != "identifier_found":
            extra["text"] = params["text"]
        trace.write(
            "memory_write",
            scope=self.access.scope,
            source=REMEMBER,
            items=items,
            result=outcome["result"],
            **extra,
        )
        shown = ("result", "memory_id", "text", "reason")
        return {k: outcome[k] for k in shown if outcome.get(k) is not None}
