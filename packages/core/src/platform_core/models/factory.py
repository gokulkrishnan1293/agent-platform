"""One model entry point, with routing and credentials controlled by deploy settings."""

from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_core.runnables import Runnable

from platform_core.config import LlmMode, Settings
from platform_core.definitions.common import ModelSettings, Reasoning
from platform_core.models.fake import reply
from platform_core.models.fake_stream import FakeStreamingChat, with_reasoning
from platform_core.models.okta_token import OktaTokenSource

# Provider generation options only. Never let definition params replace the endpoint or credentials.
# reasoning_effort stays for versions published before `reasoning`; save refuses it in new drafts.
OPTIONS = {
    "top_p",
    "top_k",
    "seed",
    "stop",
    "presence_penalty",
    "frequency_penalty",
    "reasoning_effort",
    "parallel_tool_calls",
    "tool_choice",
    "timeout",
    "response_format",
}


def make_chat_model(
    settings: Settings,
    tokens: OktaTokenSource,
    model: ModelSettings,
    tools: list[dict[str, Any]],
    messages: list[BaseMessage],
) -> Runnable[Any, BaseMessage]:
    if settings.llm_mode == LlmMode.FAKE:
        message = reply(messages, tools)
        return FakeStreamingChat(message=with_reasoning(message) if model.reasoning else message)
    if not settings.llm_base_url or not model.name:
        raise ValueError("Set LLM_BASE_URL and select a model")
    from langchain_litellm import ChatLiteLLM

    params = model.params or {}
    if params.keys() - OPTIONS:
        raise ValueError("Unsupported model parameters: " + ", ".join(sorted(params.keys() - OPTIONS)))
    options: dict[str, Any] = {k: v for k, v in model.to_json().items() if k in {"temperature", "max_tokens"}}
    chat: BaseChatModel = ChatLiteLLM(
        model=f"litellm_proxy/{model.name}",
        api_base=settings.llm_base_url,
        api_key=tokens.token() if tokens.configured() else None,
        model_kwargs={**params, **reasoning_options(model.reasoning)},
        **options,
    )
    return chat.bind_tools(tools)


def reasoning_options(reasoning: Reasoning | None) -> dict[str, Any]:
    """LiteLLM's names for a reasoning setting; it translates them for each provider."""
    if reasoning is None:
        return {}
    if reasoning.budget_tokens is not None:
        return {"thinking": {"type": "enabled", "budget_tokens": reasoning.budget_tokens}}
    return {"reasoning_effort": reasoning.effort}
