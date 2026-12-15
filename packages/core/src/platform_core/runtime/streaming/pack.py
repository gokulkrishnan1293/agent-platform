"""Delta payloads under Postgres's NOTIFY limit (8,000 bytes); a part too large for one is split."""

import json
from typing import Any

LIMIT = 7900


def _dump(header: dict[str, Any], parts: list[dict[str, Any]]) -> str:
    return json.dumps({**header, "parts": parts}, ensure_ascii=False, separators=(",", ":"))


def _fits(header: dict[str, Any], parts: list[dict[str, Any]], limit: int) -> bool:
    return len(_dump(header, parts).encode()) <= limit


def pack(header: dict[str, Any], parts: list[dict[str, Any]], limit: int = LIMIT) -> list[str]:
    """The parts in order, as few JSON payloads as fit; each payload repeats the header."""
    payloads: list[str] = []
    current: list[dict[str, Any]] = []
    queue = list(parts)
    while queue:
        part = queue.pop(0)
        if _fits(header, [*current, part], limit):
            current.append(part)
        elif current:
            payloads.append(_dump(header, current))
            current = []
            queue.insert(0, part)
        else:
            half = max(len(part["text"]) // 2, 1)
            if half >= len(part["text"]):
                raise ValueError("delta header leaves no room for text")
            queue[0:0] = [{**part, "text": part["text"][:half]}, {**part, "text": part["text"][half:]}]
    if current:
        payloads.append(_dump(header, current))
    return payloads
