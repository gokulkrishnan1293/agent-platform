# Roadmap

Each slice ends with a check that says it is done. A slice is not started until the previous one's check passes.
Status is updated in the same change that completes a slice.

| # | Slice | Done when | Status |
|---|---|---|---|
| 0 | **Foundations.** uv workspace with `core`, `db`, `tools`, `api`, `worker`; `deploy/docker-compose.yml` with Postgres + pgvector; Alembic baseline; Makefile; CI running lint and tests; file-size check (`scripts/check_file_size.py`, `.file-size-allow`); React app shell with Tailwind tokens. | `make setup && make db-up && make migrate && make lint && make test` passes on a clean machine; a 101-line file fails `make lint`; the UI loads and `/health` reports the database. | Done |
| 1 | **Contracts and registry schema.** Pydantic models for every contract in `docs/contracts/`; tests that they match the JSON Schemas; migration `0001_registry`. | Every example in `contracts/examples/` validates against its schema and round-trips through the pydantic model; invalid variants are rejected by both. `0001_registry` upgrades, downgrades and upgrades again cleanly, and the SQLAlchemy models match the migrated database. | Done |
| 2 | **Tools.** `@tool` decorator, `ToolContext`, registry, sync to `tools`; object store; migration `0002_runs` (for `tool_test` runs and uploads) and `POST /blobs`; three document tools on the synthetic sample (`split_document`, `read_page`, `read_page_map`); schema lock; Tools catalog with "try it". | A new tool added in code appears in the catalog after restart and can be tried from the UI. | Done |
| 3 | **Skills and agents.** Skill drafts, publish, diff; agent drafts with save-time validation; publish (ungated for now); Build tab with React Flow canvas, inspector and JSON view, model picker from the proxy's model list; Skill and Contract tabs; agents list and drawer. | An agent with a tool step and an agent step is built and published entirely in the UI; an invalid reference is shown on the node. | Done |
| 4 | **Runtime and runs.** Graph builder, agent-step loop with `submit_output`, `for_each`, model factory and event callback, worker and job queue (tables exist from slice 2), checkpoints; playground sessions; SSE; run inspector (Steps, Timeline, Replay). | The sample document runs through a reader agent (`for_each` over pages) and a coder-style agent in the playground, streams live, and replays in the inspector with context breakdowns. A killed worker's run resumes on another. | Done |
| 5 | **Evaluation.** Eval sets and cases (manual, JSONL, from playground), comparison engine, scorers, eval runs, compare view, publish gate. | Publishing a draft that scores below the gate is refused; a passing one publishes; two eval runs compare side by side. | Done |
| 6 | **Memory.** Migration `0005_memory` (memories, episodes, reviews, feedback tables); `match`/`compare` on item collections; `load_memory` with full-text recall and `memory_used` citations; `write_episode`; playground feedback (input-hash case key) and feedback job (diff, corrections, credit); promotion to candidate lessons, approval, demotion; identifier check; memory `frozen` snapshots for eval runs; Memory and Review tabs, Correct output, memory in the run inspector. | Correcting a playground output three times on similar cases yields a candidate lesson; once approved it is loaded and cited on the next run; memory `off` runs never see it. | Done |
| 7 | **Applications.** Applications, pinning, application memory scope, feedback policy with mapper tool, feedback API, window and `unreviewed` maintenance job. | A consuming system's final answer sent a day later produces corrections in that application's scope only; a second application using the same agent sees none of it. | Done |
| 8 | **Reference application proof.** ER appeal agents (reader, diagnosis, service, MAR) built through the UI from tools and skills on a synthetic eval set of ~30 cases. | No core code change was needed to build the second and later agents; memory `frozen` beats memory `off` on the held-out cases on at least one of: F1, tool calls, tokens. | Planned ([plan](#slice-8-plan)) |

## Slice 8 plan

Agreed 14 December 2026, before any slice 8 code. Slice 7's check was verified the same day (lint, tests, and the
application demo: corrections land in `sample_claims` only; a second application linked to the same agent sees none).

**Needs the LiteLLM proxy.** The fake model ignores memory, so "`frozen` beats `off`" can only be shown with a real
model. Parts 1 and 2 can be built in `LLM_MODE=fake`; part 3 cannot. Before part 1, run one playground run of
`sample.coder` with `LLM_MODE=proxy`: the Okta token flow and `litellm_proxy/<model>` routing are untested against a
real proxy, and the chosen model must support tool calling (agent steps return output through `submit_output`).

1. **Platform gaps** (core changes allowed, all before the second reference agent):
   - Eval runs with memory `frozen` on an application's scope: `EvalRunIn` takes an optional `application`; today it
     snapshots only the playground ([07-evaluation.md](07-evaluation.md#memory-on-vs-off)).
   - Application **Evals** tab ([10-ui.md](10-ui.md)): KPI tiles, memory on vs off side by side, where corrections land.
   - Page map building: `read_page_map` returns empty types until a page map is written; add a tool that writes it,
     called by the reader agent.
2. **Reference application** (tools, data and config only):
   - Tools: `documents/validate_evidence`; `coding/lookup_icd`, `lookup_code`, `lookup_ndc`, each with a small
     reference code set in its area; one mapper tool per agent for the application's feedback policy.
   - Synthetic eval set: a generator for ~30 ER records (PDF with text layer) and gold answers, split 20 training /
     10 held-out ([open question 13](open-questions.md)). No real patient data.
   - Skills and agents reader, diagnosis, service and MAR, built in the UI; a seed script reproduces them.
3. **Proof:**
   - No core change: `packages/core` and `services/` unchanged between publishing the second and the fourth agent.
   - Learning: run the 20 training cases through an `appeal` application, send final answers via the feedback API,
     approve the lessons; then eval the 10 held-out cases with memory `frozen` (application scope) and `off`, and
     compare F1, tool calls and tokens.

## After phase 1 (not scheduled)

Flows composing several agents with code nodes (merge, reconcile), embeddings in memory recall, reflection step,
branches in agent steps, S3 blob storage, AgentCore or A2A deployment, retention jobs,
SSO and roles. See [decisions/0013](decisions/0013-deferred-from-spec-v2.md).
