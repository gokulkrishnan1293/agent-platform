"""Reasoning on a model call's event (docs/08-runs-and-events.md#events): tokens, summary, full text."""

from typing import Any

from langchain_core.messages import AIMessage


def estimate(value: str) -> int:
    return (len(value) + 3) // 4


def reasoning_fields(message: AIMessage, reported: dict[str, Any]) -> dict[str, Any]:
    """What the provider returned about its reasoning; empty when it didn't reason.

    `reasoning` (the full text) is kept in the event payload; the summary is the first 2,000 characters.
    Tokens come from the usage details, then the proxy's own, then an estimate from the text.
    """
    text = message.additional_kwargs.get("reasoning_content")
    text = text if isinstance(text, str) else ""
    blocks = message.additional_kwargs.get("thinking_blocks")
    blocks = blocks if isinstance(blocks, list) else []
    redacted = any(isinstance(b, dict) and b.get("type") == "redacted_thinking" for b in blocks)
    usage = message.usage_metadata
    tokens = (usage.get("output_token_details") or {}).get("reasoning") if usage else None
    if tokens is None:
        tokens = (reported.get("completion_tokens_details") or {}).get("reasoning_tokens")
    if not (text or tokens or redacted):
        return {}
    fields: dict[str, Any] = {"reasoning_tokens": tokens if tokens is not None else estimate(text)}
    if text:
        fields |= {"reasoning_summary": text[:2000], "reasoning": text}
    if redacted:
        fields["reasoning_redacted"] = True
    return fields
