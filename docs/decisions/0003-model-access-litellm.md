# 0003 All models through the LiteLLM proxy

Status: Accepted · 2026-12-14 (revised the same day: direct provider use in development removed)

## Context
Company policy: every model call goes through the LiteLLM proxy. No direct provider access, in any environment.

## Decision
Agent steps use `ChatLiteLLM` from `langchain-litellm`, created only by `make_chat_model` in `core`, always as
`litellm_proxy/<name>` against `LLM_BASE_URL`. Agent definitions store the proxy's model name. Authentication to the
proxy is a pluggable provider: a static key or Okta client credentials. No code imports a provider SDK, and no
environment holds a provider API key.

## Consequences
- Changing models or providers is proxy configuration, not platform code.
- Offline development and unit tests use a fake chat model (`LLM_MODE=fake`); proxy tests need credentials.
- Output always comes through the `submit_output` tool and is validated, so provider differences in structured output
  don't matter.
- Provider-specific features (prompt caching, extended thinking) are passed as extra params through the proxy and
  tested before use.
- Open: which proxy developers use (open-questions #1).

## Replaces
SPEC_v2's own `LiteLLMClient`/`MockLLMClient`, the `ModelClient` wrapper discussed earlier, and the first version of
this record, which allowed calling Anthropic directly in development.
