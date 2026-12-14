# 0003 Models through langchain-litellm

Status: Accepted · 2026-12-14

## Context
Company policy routes model access through LiteLLM. Running the LiteLLM proxy locally is extra setup we don't need yet.

## Decision
Agent steps use `ChatLiteLLM` from `langchain-litellm`, created only by `make_chat_model` in `core`. In development the
model string is `anthropic/<model>` with an Anthropic API key; later it is `litellm_proxy/<name>` with `LLM_BASE_URL`.
No code imports a provider SDK.

## Consequences
- Switching to the proxy is a configuration change.
- Output always comes through the `submit_output` tool and is validated, so provider differences in structured output
  don't matter.
- Provider-specific features (prompt caching, extended thinking) are passed as extra params and tested before use.
- Open: confirm direct Anthropic use in development is allowed (open-questions #1).

## Replaces
SPEC_v2's own `LiteLLMClient`/`MockLLMClient` and the `ModelClient` wrapper discussed earlier.
