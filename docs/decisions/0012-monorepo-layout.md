# 0012 Monorepo, separately built packages

Status: Accepted · 2026-12-14

## Decision
One repo with a uv workspace: `packages/core`, `packages/db`, `packages/tools`, `services/api`, `services/worker`, plus
`web/`. Each has its own `pyproject.toml` (or `package.json`), version and tests. Dependencies point one way:
`core` depends on nothing internal; `db` and `tools` on `core`; `api` on `core` and `db`; `worker` on `core`, `db` and
`tools`.

## Consequences
- Agents are not packages: they live in Postgres. Only tools and the framework are code.
