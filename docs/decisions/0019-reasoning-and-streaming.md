# 0019 Agent steps can reason, the reasoning is kept, and model output streams live

Status: Accepted · 2026-12-15

## Context
Some models can reason before they answer (extended thinking, reasoning effort). Until now an agent step could only
ask for it through `params.reasoning_effort`, the reasoning was dropped ("hidden model reasoning is not stored"),
and every model call was made with `ainvoke`. A `model_call` event therefore appeared only once the whole call had
finished, and nobody could see what a long reasoning call was doing while it ran.

`langchain-litellm` 0.12 already does most of it: it surfaces reasoning text as
`additional_kwargs["reasoning_content"]` and reasoning tokens in the usage details, and streams with
`stream_options.include_usage` so token counts and cost survive streaming. It also keeps signed `thinking_blocks` and
sends them back on the next turn, which Anthropic requires when thinking is combined with tool use, but only on routes
it can place. Building this slice showed that `litellm_proxy/`, the platform's only route, is not one of them
([open question 24](../open-questions.md)).

## Decision
- **Reasoning is a model setting.** `model.reasoning: {effort, budget_tokens}` on an agent or an agent step. The model
  factory sends `budget_tokens` as LiteLLM's `thinking` and `effort` alone as `reasoning_effort`. LiteLLM translates
  both for each provider, so there is still no provider SDK (0003). `reasoning_effort` and `thinking` are no longer
  accepted in `params`, except in versions published before this change.
- **Reasoning is kept.** Each `model_call` event records `reasoning_tokens`, a `reasoning_summary` (the first 2,000
  characters) and whether the provider redacted any of it. The full text goes in the event's payload. The run
  inspector shows reasoning labelled as reasoning. This replaces "hidden model reasoning is not stored".
- **Model output streams.** The agent-step loop calls `astream` and adds the chunks together into the same final
  message, so validation, limits and checkpoints don't change. While a call runs, the worker sends **deltas**
  (reasoning text, visible text and tool-call argument fragments) in batches with `pg_notify` on the run's channel.
  The SSE stream forwards them as `event: delta`.
- **Deltas are not events.** They have no `seq`, are not stored and are not resumed. The final `model_call` event
  stays the record, so replay, resume and the gapless event log are unchanged.
- **Consuming systems may read deltas.** `GET /runs/{id}/events` is open to them already, and a workflow run's stream
  carries its child runs' deltas. Deltas are **provisional and unvalidated**, including a `submit_output` that is
  still being written. A consumer that uses them accepts that. The run's output (`run_finished`, `GET /runs/{id}`)
  is always validated: validation is optional for the consumer, never for the run.

## Consequences
- The agent-definition contract (`model_settings.reasoning`) and the run-event contract (`model_call` reasoning
  fields) change. The SSE stream gains a `delta` event that is outside the run-event contract.
- Reasoning text can quote inputs. It is stored and retained like every other part of a run
  ([open question 10](../open-questions.md)).
- Whether a model supports reasoning, and which settings it rejects (temperature with Anthropic thinking, a forced
  `tool_choice`), depends on the provider. The platform only warns when a draft is saved. The proxy's error fails the
  call ([open question 21](../open-questions.md)).
- A worker that dies mid-call loses that call's deltas. The resumed run calls the model again and streams afresh.
- `MODEL_STREAMING=false` falls back to `ainvoke` if a proxy or model misbehaves when streaming.
- Pushing deltas to consuming systems (webhooks, a dedicated stream endpoint) is left until after phase 1.

## Replaces
The rule in 08-runs-and-events that hidden model reasoning is not stored, and `params.reasoning_effort` as the only way
to ask for reasoning.
