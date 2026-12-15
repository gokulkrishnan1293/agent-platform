# 2. Architecture

## Components

```
            React UI (web/)
                │  HTTP + SSE
                ▼
        API (services/api)  ───────────────┐
        FastAPI: registry CRUD, runs,      │ enqueue jobs
        feedback, evals, SSE               │
                │                          ▼
                │                   Postgres (Docker)
                │                   registry · runs · events · jobs · memory · checkpoints
                │                          ▲
                │                          │ claim jobs (FOR UPDATE SKIP LOCKED)
                │                   Worker (services/worker)
                │                   builds LangGraph graph from agent version, runs it,
                │                   writes events, episodes, feedback, eval results
                │                          │
                │                          ├── tools (packages/tools) ── blob storage (local dir → S3)
                │                          └── models via langchain-litellm
                │                                 → LiteLLM proxy (the only route to any model)
```

- The **API** never runs agents. It validates, writes rows, enqueues jobs and streams events. The one thing it runs
  itself is a tool test ("Try it"): a single deterministic tool call under its deadline
  ([04-tools.md](04-tools.md#registry-and-sync)).
- The **worker** runs every job kind: `run`, `feedback`, `eval`, `promotion`, `maintenance`. Several workers can run
  side by side; the job queue makes that safe.
- **Postgres** is the only stateful service. LangGraph checkpoints use `langgraph-checkpoint-postgres` in the same
  database, so a worker that dies mid-run is resumed by another from the last checkpoint.
- **Blob storage** holds files and large payloads (uploaded documents, page images, big tool results). Rows hold a
  reference and a checksum. Local directory in development, S3 later, behind one interface
  ([04-tools.md](04-tools.md#storage)).

## Tech stack

| Concern | Choice | Decision |
|---|---|---|
| Language (backend) | Python 3.12, uv workspace, one lockfile | [0012](decisions/0012-monorepo-layout.md) |
| Agent engine | LangGraph (fixed) | [0002](decisions/0002-langgraph-engine.md) |
| Model access | `langchain-litellm` (`ChatLiteLLM`) → LiteLLM proxy, always, in every environment | [0003](decisions/0003-model-access-litellm.md) |
| Database | Postgres 16 with pgvector, Docker Compose; SQLAlchemy 2 + psycopg 3; Alembic | [0004](decisions/0004-postgres-single-store.md) |
| API | FastAPI, pydantic v2 | |
| Jobs | Postgres table, `FOR UPDATE SKIP LOCKED`; no Redis | [0010](decisions/0010-worker-and-job-queue.md) |
| Front end | React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, React Router, `@xyflow/react` + ELK layout, CodeMirror for markdown/JSON | [0011](decisions/0011-react-flow-builder.md), [0015](decisions/0015-small-files-and-tailwind.md) |
| Tests | pytest; LangChain `GenericFakeChatModel` for unit tests; Vitest + Playwright for the UI | |

Pin LangChain, LangGraph and `langchain-litellm` versions in `uv.lock`; they move quickly.

## Model access

Three pieces in `core`, and nothing else in the codebase imports a model provider:

1. **Model factory** — `make_chat_model(settings)` turns an agent step's model settings (name, temperature, max
   tokens, reasoning, extra params) into `ChatLiteLLM(model="litellm_proxy/<name>", api_base=LLM_BASE_URL, api_key=<token>)`.
   `<name>` is the model id **exactly as the proxy lists it**. Some ids carry a provider prefix
   (`bedrock/…`, `anthropic/…`) and some don't; the platform never adds, strips or rewrites anything except the
   `litellm_proxy/` routing prefix that `ChatLiteLLM` needs. The token comes from Okta client credentials, cached and
   refreshed before expiry. `reasoning` becomes LiteLLM's `thinking` or `reasoning_effort`
   ([03-agents.md](03-agents.md#reasoning)). The agent-step loop streams each call (`astream`) unless
   `MODEL_STREAMING=false`, and adds the chunks together into the final message.
2. **Model catalog** — `list_models()` calls the proxy's model list endpoint (`GET {LLM_BASE_URL}/v1/models`, with
   the same Okta token) and caches the result for 5 minutes. It feeds the model picker in the agent builder
   (`GET /models`), draft validation (a model the proxy doesn't list is a warning on the step) and the publish gate
   (an unlisted model blocks publishing). If the proxy can't be reached, the picker falls back to free text with a
   warning, and publish stays blocked until the model is confirmed.
3. **Event callback** — a LangChain callback handler attached to every run. It records each model call (tokens from
   `usage_metadata`, latency, model, context breakdown, reasoning, and cost when the proxy reports it) and each tool
   call as events. While a call streams, it sends batched deltas to the run's channel
   ([08-runs-and-events.md](08-runs-and-events.md#streaming)).

All model traffic, in every environment, goes through the LiteLLM proxy; nothing calls a provider directly. Unit tests
and offline development use `LLM_MODE=fake`, which swaps the factory for a fake chat model; tests that need the proxy
are marked and skipped without credentials. The proxy's `mock_response` covers end-to-end tests without a provider
call.

## Repo layout

```
agent-platform/
├── pyproject.toml                uv workspace root; uv.lock; .python-version
├── packages/
│   ├── core/                     platform_core
│   │   ├── definitions/          pydantic models for every contract (agent, step, tool, skill, run, event, memory…)
│   │   ├── registry/             @tool decorator, ToolContext, registry, sync
│   │   ├── authoring/            draft validation (references, types, registry lookups), publishing, skill diffs
│   │   ├── runtime/              graph builder, agent-step loop, reference resolver, locked steps
│   │   ├── models/               model catalog (proxy model list, Okta token); later model factory, event callback
│   │   ├── memory/               write/read paths, promotion rules
│   │   ├── compare/              comparison engine (feedback + evals)
│   │   ├── events/               event writer
│   │   └── storage/              blob storage interface (local, S3 later)
│   ├── db/                       platform_db: SQLAlchemy models, repositories, Alembic migrations
│   └── tools/                    platform_tools: the tool library, grouped by area
│       ├── documents/            split_document, render_page, read_page, page_map…
│       └── coding/               lookup_code… (reference-application tools)
├── services/
│   ├── api/                      platform_api (FastAPI)
│   └── worker/                   platform_worker
├── web/                          React app (layout in 13-code-conventions.md)
├── scripts/                      check_file_size.py and other repo checks
├── deploy/
│   └── docker-compose.yml        postgres+pgvector (later: litellm, api, worker, web)
├── docs/                         this spec
└── Makefile                      setup, db-up, migrate, dev, test, lint
```

Each package has its own `pyproject.toml`, version and tests, so it can be built, tested and released on its own.
Inside each package, code is grouped by area in small files; see [13-code-conventions.md](13-code-conventions.md).
Dependency direction is one way: `tools → core`, `db → core`, `api → core, db, tools`, `worker → core, db, tools`.
`core` depends on nothing in this repo.

## Local development

- `make db-up` starts Postgres in Docker; `make migrate` runs `alembic upgrade head`.
- `make dev` runs API (:8000), worker and Vite (:5173).
- `.env` holds `DATABASE_URL`, `LLM_MODE` (`proxy` or `fake`), `LLM_BASE_URL` (the company LiteLLM proxy),
  `OKTA_TOKEN_URL` / `OKTA_CLIENT_ID` / `OKTA_CLIENT_SECRET` / `OKTA_SCOPE` (the proxy client), `BLOB_DIR`,
  `IMAGE_MAX_BYTES` / `IMAGE_MAX_COUNT` (images per model call, [03-agents.md](03-agents.md#images)),
  `MODEL_STREAMING` (default `true`; `false` calls models without streaming), `CORS_ORIGINS`. `.env` is
  git-ignored; `.env.example` lists the names with no values. Until the Okta values are filled in, run with
  `LLM_MODE=fake`; the model picker then shows free text.
- Synthetic sample documents live in `data/samples/`. No real patient data anywhere in the repo or the dev database.
