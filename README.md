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

## Try a playground run

With `LLM_MODE=fake` and `make dev` running, use a second terminal to run
`uv run python scripts/playground_demo.py` once in a fresh development database. It creates and publishes
three sample skills and two sample agents via the local API. It stops on a name conflict.

1. Open [sample.reader](http://localhost:5173/agents/sample.reader?tab=playground&version=1.0.0),
   upload `data/samples/er-record-sample.pdf` and choose **Run agent**. The reader splits the PDF,
   calls `read_page` for each page and returns seven text records in order.
2. Choose **Copy output**. Open [sample.coder](http://localhost:5173/agents/sample.coder?tab=playground&version=1.0.0),
   choose **Use JSON**, paste the whole object and run it. Fake mode simulates tool calls and returns
   schema-shaped example values. It does not perform real classification.
3. Choose **Open run** on either result. Select a step, filter the timeline to model calls, or scrub through
   **Replay**. Selecting a model call shows estimated context sizes and its visible decision summary.

Run additional workers with `make worker` using the same database and blob directory. The worker creates the
`checkpoints` schema on first startup. A worker that loses its 30-second lease can be replaced. Completed
graph nodes resume from Postgres. In-flight calls may repeat, so external tools should be idempotent.

## Watch memory form

Playground runs use memory `on` by default: each run loads the agent's playground memory and writes an episode.

1. Run [sample.coder](http://localhost:5173/agents/sample.coder?tab=playground&version=1.0.0) three times with
   different page text. After each run choose **Correct output** and change a finding's `evidence`.
2. After the third correction, the **Memory** tab shows a candidate lesson and the agent card shows `1 to review`.
3. Approve it and run again. The output's items show the lesson as cited, and the run's `memory_read` event lists it.
   A run with memory `off` loads nothing and writes nothing.

Correcting the same input again replaces the earlier correction. **Reset** in the Memory tab clears playground
memory; runs and feedback stay. Rules are in [docs/06-memory.md](docs/06-memory.md).

## Try an application

After the playground demo, with `make dev` running, run `uv run python scripts/application_demo.py`. It creates
the application `sample_claims`, links `sample.coder@1.0.0` with a feedback policy, runs case `CLAIM-1` the way a
consuming system would (`POST /applications/sample_claims/runs`), then sends that case's final answer in the
system's own format (`POST /applications/sample_claims/feedback`). The policy's mapper tool,
`sample_final_to_findings`, turns it into the agent's output contract.

1. Open [Application Studio](http://localhost:5173/applications?app=sample_claims). **Feedback** shows the answer
   with `1 corrected`; **Memory** shows the correction in `sample_claims` only; **Runs** opens the run inspector.
2. Link `sample.coder` to a second application. Its memory starts empty and stays empty: feedback for one
   application never reaches another, or the playground.
3. Run the script again with another case key (`... application_demo.py CLAIM-2`). After three cases with the same
   change, a candidate lesson waits in that application's **Memory** tab.

Episodes wait `window_days` (14 in the demo policy) for a final answer; a maintenance job then marks them
`unreviewed`. Rules are in [docs/09-applications.md](docs/09-applications.md).
