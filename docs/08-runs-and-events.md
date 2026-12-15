# 8. Runs, jobs and events

Contracts: [contracts/run.schema.json](contracts/run.schema.json),
[contracts/run-event.schema.json](contracts/run-event.schema.json).

## Runs

A run is one execution of one agent version (or draft snapshot) on one input, or of one application version's
workflow. A workflow run starts one **child run** per agent step (per element under `for_each`); child runs are
ordinary agent runs that name their parent ([09-applications.md](09-applications.md#running)).

| Field | Meaning |
|---|---|
| `id` | `run_<ulid>` |
| `agent`, `agent_version`, `definition_hash` | What ran (agent runs) |
| `application_version`, `definition_hash` | What ran (workflow runs); also set on an application's agent runs |
| `parent_run_id`, `parent_step_id`, `item_index` | On child runs: the workflow run and step that started them |
| `children` | On workflow runs: step, element, run id, agent and status of each child run |
| `tool` | What ran (`tool_test` runs): `{name, version}` |
| `mode` | `playground`, `application`, `eval`, `tool_test` |
| `application_id` | For application runs |
| `case_key` | The consuming system's key for the case (application runs), used by feedback |
| `memory_mode` | `on`, `frozen`, `off` |
| `input`, `output` | Validated against the agent's contracts; large parts stored as blob references |
| `status` | `queued → running → succeeded | failed | cancelled` |
| `error` | Code, message, failing step |
| `usage` | Tokens in/out, model calls, tool calls, duration |
| `session_id` | Playground session, for grouping runs in the UI |

Run status changes only through the worker, except `cancelled` (API sets a flag; the worker stops at the next node)
and `tool_test` runs.

**`tool_test` runs** ("Try it" in the Tools catalog) name a `tool` (exact version) instead of an agent and have no
`definition_hash`. The API creates and finishes them itself, in one request: `run_started`, one `tool_call`
(`called_by: step`), `run_finished`. Memory mode is `off`. They show in the tool's recent calls and the runs list,
and count in the catalog's tool metrics.

## Jobs

One `jobs` table is the queue for all background work.

| Kind | Payload | Enqueued by |
|---|---|---|
| `run` | run id | API (`POST /runs`, `POST /applications/{app}/runs`). A workflow run's child runs execute inside its job, not as jobs of their own |
| `feedback` | feedback id | API (`POST /feedback`) |
| `eval` | eval run id | API (`POST /eval-runs`) |
| `promotion` | memory scope | Feedback job |
| `maintenance` | task name | Schedule: `expire_memory`, `mark_unreviewed` (each re-queues itself every 15 minutes; a worker queues any missing one at start); clean blobs later |

Workers claim with `SELECT … FOR UPDATE SKIP LOCKED`, hold a lease (`locked_until`) they renew, and retry with backoff
up to `max_attempts`. A run job that is retried resumes from its LangGraph checkpoint.

## Events

Every step, model call, tool call and memory access writes one event. Events are written by the callback and the
runtime, never by tool or skill authors (tools may add `log` events through `ToolContext`).

| Kind | When | Key fields |
|---|---|---|
| `run_started`, `run_finished` | Run boundaries | status, usage |
| `step_started`, `step_finished` | Each step (each `for_each` element has its own `item_index`) | step id, type, duration, output ref; `child_run_id` on workflow agent steps |
| `model_call` | Each model call | model, tokens in/out, latency, cost (if the proxy reports it), skill sha256, **context breakdown**, images in the context, tool calls requested, decision summary, **reasoning** |
| `tool_call` | Each tool call, from a tool step or from a model | tool name and exact version, args ref, result ref, status, duration, called_by (`step` / `model`) |
| `memory_read` | `load_memory` and `recall_memory` | source, query (`recall_memory`), items with rank and score |
| `memory_write` | `write_episode`, feedback job, `remember` | source, item ids, kind; for `remember` the result (`saved`, `supported`, `already_known`, `rejected`), reason and how it matched |
| `validation` | Output validation | passed, errors |
| `log` | Tool-written messages | level, message |
| `error` | Any failure | code, message |

Each event has `id`, `run_id`, `seq` (gapless per run), `parent_id` (the step or model call it belongs to), `step_id`,
`item_index`, `ts`, `kind` and `data`. Large values go to blob storage with a checksum.

**Context breakdown** on `model_call` events: estimated tokens per section — `preamble`, `skill`, `memory`, `inputs`,
`tool_results`, `history`, `images` — so the run inspector can show what filled the context at every call. Images
are estimated at a flat 1,000 tokens each; the proxy's reported `tokens_in` stays the real total.

**Images** on `model_call` events list every image in that call's context: blob reference and the input `path` it
came from. Events never hold image bytes; the inspector loads them through `GET /blobs/{id}`.

Events record what happened and the decisions in structured fields. **Decision summary** on `model_call` events is
the visible text the model returned alongside its tool calls, truncated to 2,000 characters; skills may ask for a
one-line reason before each tool call so the inspector has one to show.

**Reasoning** on `model_call` events, when the step asked for it ([03-agents.md](03-agents.md#reasoning)):
`reasoning_tokens` (from the proxy's usage details; part of `tokens_out`), `reasoning_summary` (the first 2,000
characters of the reasoning text) and `reasoning_redacted` (the provider withheld some of it). The full reasoning text
is kept in the event's payload (`GET /runs/{id}/events/{event_id}/payload`). Providers that return only a summary, or
nothing, leave the text short or absent; `reasoning_tokens` still counts. Thinking sent back with earlier messages is
estimated in the context breakdown's `history`.

## Streaming

`GET /runs/{id}/events` is Server-Sent Events: `event: <kind>`, `id: <seq>`, final `event: done`. Clients resume with
`Last-Event-ID`. The API reads new events from Postgres, woken by `LISTEN/NOTIFY` on the run's channel; the client
de-duplicates by `seq`.

**Deltas** ([decisions/0019](decisions/0019-reasoning-and-streaming.md)). While a model call streams, the worker
sends what has arrived since the last batch, about every 150 ms, as a `pg_notify` payload on the run's channel and,
for a child run, on its parent's channel too. The API forwards each one as `event: delta` with no `id`:

```json
{"run_id": "run_…", "step_id": "find_diagnoses", "item_index": null, "turn": 4,
 "parts": [{"type": "reasoning", "text": "…"}, {"type": "text", "text": "…"},
           {"type": "tool_args", "call": 0, "tool": "submit_output", "text": "{\"diag"}]}
```

- Deltas are not events: no `seq`, not stored, not resumed, and not part of the run-event contract. A client that
  connects or reconnects mid-call sees only what arrives after that. The `model_call` event that follows is the
  record of the call, and replaces the deltas in the inspector.
- A payload stays under Postgres's 8,000-byte limit; a larger batch is split.
- Deltas are not sent for eval runs, nor at all when `MODEL_STREAMING=false`.
- **Provisional.** Deltas are the model's output as it arrives, before any check. A consuming system may read them,
  for example to show a draft answer early from `submit_output`'s arguments, but they are not validated and may be
  refused by validation. The run's output in `run_finished` and `GET /runs/{id}` is always validated.

## Retention

Phase 1 keeps everything. A retention policy (hot days in Postgres, archive to object storage) is an open question;
runs must at least be kept for the longest feedback window of any application.
