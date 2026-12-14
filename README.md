# agent-platform

A generic, config-driven agent platform: tools as Python functions, agents and versioned skills as data in Postgres,
LangGraph runtime, built-in memory and evaluation.

Start with the spec: [docs/README.md](docs/README.md).

## Getting started

Needs [uv](https://docs.astral.sh/uv/), Node 20+ with npm, and Docker.

```sh
make setup     # Python workspace, web packages, .env from .env.example
make db-up     # Postgres 16 + pgvector in Docker
make migrate   # alembic upgrade head
make dev       # API on :8000, worker, UI on http://localhost:5173
make lint      # ruff, mypy, eslint, prettier, tsc, and the 100-line file check
make test      # pytest (needs the database) and vitest
```

`LLM_MODE=fake` (the default) runs without the LiteLLM proxy. Set `POSTGRES_PORT` if 5432 is taken, and match it in
`DATABASE_URL`.
