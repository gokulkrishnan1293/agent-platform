"""One model entry point, with routing and credentials controlled by deploy settings."""

from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import BaseMessage
from langchain_core.runnables import Runnable

from platform_core.config import LlmMode, Settings
from platform_core.definitions.common import ModelSettings
from platform_core.models.fake import reply
from platform_core.models.okta_token import OktaTokenSource

# Provider generation options only. Never let definition params replace the endpoint or credentials.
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
        return GenericFakeChatModel(messages=iter([reply(messages, tools)]))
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
        model_kwargs=params,
        **options,
    )
    return chat.bind_tools(tools)
