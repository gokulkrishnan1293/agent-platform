"""Collects a streaming call's fragments and sends them about every 150 ms."""

import asyncio
import time
from collections.abc import Callable
from typing import Any

from langchain_core.messages import AIMessageChunk

from platform_core.runtime.streaming.pack import pack

Publish = Callable[[str], None]
"""Sends one delta payload (JSON) to the run's listeners; the worker sends it with pg_notify."""

INTERVAL = 0.15


class DeltaBatcher:
    def __init__(self, publish: Publish, header: dict[str, Any], interval: float = INTERVAL):
        self.publish, self.header, self.interval = publish, header, interval
        self.pending: list[dict[str, Any]] = []
        self.tools: dict[int, str] = {}
        self.sent = time.monotonic()

    async def add(self, chunk: AIMessageChunk) -> None:
        reasoning = chunk.additional_kwargs.get("reasoning_content")
        if isinstance(reasoning, str) and reasoning:
            self._append({"type": "reasoning", "text": reasoning})
        if chunk.text:
            self._append({"type": "text", "text": chunk.text})
        for piece in chunk.tool_call_chunks:
            index = piece.get("index") or 0
            if piece.get("name"):
                self.tools[index] = str(piece["name"])
            part = {
                "type": "tool_args",
                "call": index,
                "tool": self.tools.get(index),
                "text": piece.get("args") or "",
            }
            self._append(part)
        if time.monotonic() - self.sent >= self.interval:
            await self.flush()

    async def flush(self) -> None:
        parts, self.pending = self.pending, []
        self.sent = time.monotonic()
        for payload in pack(self.header, parts) if parts else []:
            await asyncio.to_thread(self.publish, payload)

    def _append(self, part: dict[str, Any]) -> None:
        last = self.pending[-1] if self.pending else None
        if last and last["type"] == part["type"] and last.get("call") == part.get("call"):
            last["text"] += part["text"]
            if part["type"] == "tool_args":
                last["tool"] = last["tool"] or part["tool"]
        else:
            self.pending.append(part)
