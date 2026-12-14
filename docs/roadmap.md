# Roadmap

Each slice ends with a check that says it is done. A slice is not started until the previous one's check passes.
Status is updated in the same change that completes a slice.

| # | Slice | Done when | Status |
|---|---|---|---|
| 0 | **Foundations.** uv workspace with `core`, `db`, `tools`, `api`, `worker`; `deploy/docker-compose.yml` with Postgres + pgvector; Alembic baseline; Makefile; CI running lint and tests; file-size check (`scripts/check_file_size.py`, `.file-size-allow`); React app shell with Tailwind tokens. | `make setup && make db-up && make migrate && make lint && make test` passes on a clean machine; a 101-line file fails `make lint`; the UI loads and `/health` reports the database. | Done |
| 1 | **Contracts and registry schema.** Pydantic models for every contract in `docs/contracts/`; tests that they match the JSON Schemas; migration `0001_registry`. | Every example in `contracts/examples/` validates against its schema and round-trips through the pydantic model; invalid variants are rejected by both. `0001_registry` upgrades, downgrades and upgrades again cleanly, and the SQLAlchemy models match the migrated database. | Done |
| 2 | **Tools.** `@tool` decorator, `ToolContext`, registry, sync to `tools`; object store; migration `0002_runs` (for `tool_test` runs and uploads) and `POST /blobs`; three document tools on the synthetic sample (`split_document`, `read_page`, `read_page_map`); schema lock; Tools catalog with "try it". | A new tool added in code appears in the catalog after restart and can be tried from the UI. | Done |
| 3 | **Skills and agents.** Skill drafts, publish, diff; agent drafts with save-time validation; publish (ungated for now); Build tab with React Flow canvas, inspector and JSON view, model picker from the proxy's model list; Skill and Contract tabs; agents list and drawer. | An agent with a tool step and an agent step is built and published entirely in the UI; an invalid reference is shown on the node. | Not started |
| 4 | **Runtime and runs.** Graph builder, agent-step loop with `submit_output`, `for_each`, model factory and event callback, worker and job queue (tables exist from slice 2), checkpoints; playground sessions; SSE; run inspector (Steps, Timeline, Replay). | The sample document runs through a reader agent (`for_each` over pages) and a coder-style agent in the playground, streams live, and replays in the inspector with context breakdowns. A killed worker's run resumes on another. | Not started |
| 5 | **Evaluation.** Eval sets and cases (manual, JSONL, from playground), comparison engine, scorers, eval runs, compare view, publish gate. | Publishing a draft that scores below the gate is refused; a passing one publishes; two eval runs compare side by side. | Not started |
| 6 | **Memory.** `load_memory`, `write_episode`, `memories`/`episodes`, playground feedback, feedback job (diff, corrections, credit), promotion to candidates, Memory tab. | Correcting a playground output three times on similar cases yields a candidate lesson; once approved it is loaded and cited on the next run; memory `off` runs never see it. | Not started |
| 7 | **Applications.** Applications, pinning, application memory scope, feedback policy with mapper tool, feedback API, window and `unreviewed` maintenance job. | A consuming system's final answer sent a day later produces corrections in that application's scope only; a second application using the same agent sees none of it. | Not started |
| 8 | **Reference application proof.** ER appeal agents (reader, diagnosis, service, MAR) built through the UI from tools and skills on a synthetic eval set of ~30 cases. | No core code change was needed to build the second and later agents; memory `frozen` beats memory `off` on the held-out cases on at least one of: F1, tool calls, tokens. | Not started |

## After phase 1 (not scheduled)

Flows composing several agents with code nodes (merge, reconcile), embeddings in memory recall, reflection step,
branches in agent steps, S3 blob storage, AgentCore or A2A deployment, retention jobs,
SSO and roles. See [decisions/0013](decisions/0013-deferred-from-spec-v2.md).
