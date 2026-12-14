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
                │                                 now: Anthropic API directly
                │                                 later: LiteLLM proxy (config change only)
```

- The **API** never runs agents. It validates, writes rows, enqueues jobs and streams events.
- The **worker** runs every job kind: `run`, `feedback`, `eval`, `promotion`, `maintenance`. Several workers can run
  side by side; the job queue makes that safe.
- **Postgres** is the only stateful service. LangGraph checkpoints use `langgraph-checkpoint-postgres` in the same
  database, so a worker that dies mid-run is resumed by another from the last checkpoint.
- **Blob storage** holds files and large payloads (uploaded documents, page images, big tool results). Rows hold a
  reference and a checksum. Local directory in development, S3 later, behind one interface.

## Tech stack

| Concern | Choice | Decision |
|---|---|---|
| Language (backend) | Python 3.12, uv workspace, one lockfile | [0012](decisions/0012-monorepo-layout.md) |
| Agent engine | LangGraph (fixed) | [0002](decisions/0002-langgraph-engine.md) |
| Model access | `langchain-litellm` (`ChatLiteLLM`); Anthropic directly now, LiteLLM proxy later | [0003](decisions/0003-model-access-litellm.md) |
| Database | Postgres 16 with pgvector, Docker Compose; SQLAlchemy 2 + psycopg 3; Alembic | [0004](decisions/0004-postgres-single-store.md) |
| API | FastAPI, pydantic v2 | |
| Jobs | Postgres table, `FOR UPDATE SKIP LOCKED`; no Redis | [0010](decisions/0010-worker-and-job-queue.md) |
| Front end | React 18, TypeScript, Vite, TanStack Query, React Router, `@xyflow/react` + ELK layout, CodeMirror for markdown/JSON | [0011](decisions/0011-react-flow-builder.md) |
| Tests | pytest; LangChain `GenericFakeChatModel` for unit tests; Vitest + Playwright for the UI | |

Pin LangChain, LangGraph and `langchain-litellm` versions in `uv.lock`; they move quickly.

## Model access

Two pieces in `core`, and nothing else in the codebase imports a model provider:

1. **Model factory** — `make_chat_model(settings)` turns an agent step's model settings (name, temperature, max
   tokens, extra params) into a `ChatLiteLLM`. The model name is a LiteLLM model string:
   `anthropic/claude-sonnet-5-5` now, `litellm_proxy/<name>` later, with `LLM_BASE_URL` set.
2. **Event callback** — a LangChain callback handler attached to every run. It records each model call (tokens from
   `usage_metadata`, latency, model, context breakdown) and each tool call as events.

Unit tests swap the factory for a fake chat model. LiteLLM's `mock_response` covers tests that go through the real
model path without a provider call.

## Repo layout

```
agent-platform/
├── pyproject.toml                uv workspace root; uv.lock; .python-version
├── packages/
│   ├── core/                     platform_core
│   │   ├── definitions/          pydantic models for every contract (agent, step, tool, skill, run, event, memory…)
│   │   ├── registry/             @tool decorator, ToolContext, registry, sync
│   │   ├── runtime/              graph builder, agent-step loop, reference resolver, locked steps
│   │   ├── models/               model factory, event callback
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
├── web/                          React app
├── deploy/
│   └── docker-compose.yml        postgres+pgvector (later: litellm, api, worker, web)
├── docs/                         this spec
└── Makefile                      setup, db-up, migrate, dev, test, lint
```

Each package has its own `pyproject.toml`, version and tests, so it can be built, tested and released on its own.
Dependency direction is one way: `tools → core`, `db → core`, `api → core, db`, `worker → core, db, tools`.
`core` depends on nothing in this repo.

## Local development

- `make db-up` starts Postgres in Docker; `make migrate` runs `alembic upgrade head`.
- `make dev` runs API (:8000), worker and Vite (:5173).
- `.env` holds `DATABASE_URL`, `ANTHROPIC_API_KEY` (dev only), `LLM_BASE_URL` (empty until the proxy),
  `BLOB_DIR`, `CORS_ORIGINS`.
- Synthetic sample documents live in `data/samples/`. No real patient data anywhere in the repo or the dev database.
