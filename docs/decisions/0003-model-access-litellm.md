# 0003 All models through the LiteLLM proxy

Status: Accepted · 2026-12-14 (revised the same day: direct provider use in development removed; company proxy,
Okta auth and model ids from the proxy's model list confirmed)

## Context
Company policy: every model call goes through the LiteLLM proxy. No direct provider access, in any environment.

## Decision
Agent steps use `ChatLiteLLM` from `langchain-litellm`, created only by `make_chat_model` in `core`, always as
`litellm_proxy/<name>` against `LLM_BASE_URL`, the company proxy, in every environment. Authentication to the proxy
is Okta client credentials. Agent definitions store the model id exactly as the proxy's model list returns it, with or
without a provider prefix; the platform treats it as opaque. The model list (`GET /v1/models` on the proxy) is the
source of truth for which models exist: it fills the builder's model picker and is checked at publish. No code
imports a provider SDK, and no environment holds a provider API key.

## Consequences
- Changing models or providers is proxy configuration, not platform code.
- Offline development and unit tests use a fake chat model (`LLM_MODE=fake`); proxy tests need credentials.
  In fake mode there is no model list: the picker takes a typed id and the publish check for listed models is
  skipped (the publish dialog says so).
- Output always comes through the `submit_output` tool and is validated, so provider differences in structured output
  don't matter.
- Provider-specific features (prompt caching, extended thinking) are passed as extra params through the proxy and
  tested before use.
- A model that disappears from the proxy's list fails new publishes; published versions that use it fail at run
  time with a clear `model_unavailable` error rather than silently switching models.

## Replaces
SPEC_v2's own `LiteLLMClient`/`MockLLMClient`, the `ModelClient` wrapper discussed earlier, and the first version of
this record, which allowed calling Anthropic directly in development.
