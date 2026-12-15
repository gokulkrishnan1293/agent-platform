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
| 8 | **Application workflows.** Application drafts and versions (migration `0007_application_versions`), live version and rollback; workflow of agent and tool steps with `after` (linear, parallel, join); workflow runs with child runs; the application opens in Build like an agent, with Contract and Versions tabs; workflow runs in the run inspector. | In `LLM_MODE=fake`, an application is built in the UI as a tool step feeding two parallel agent steps, joined by the output mapping, published as `0.1.0` and run through `POST /applications/{app}/runs`; the two child runs overlap in time, and the run opens in the inspector with each child run one click away. Feedback for one agent lands in that agent's scope only. After `0.2.0` is published, making `0.1.0` live again makes new runs use it. A worker killed mid-workflow resumes without re-running a child run that succeeded. | Done: API check passed and UI checked by hand, 15 December 2026 ([plan](#slice-8-plan)) |
| 9 | **UI workspace** ([decisions/0018](decisions/0018-ui-workspace.md)). Left menu with Jump to (⌘K) in place of the studio switch; activity tiles on list pages; one object page for agents and applications, applications at `/applications/:name`; Build filling the viewport on a light canvas, with a problems bar and an inspector that follows the selection; changes against live on the application canvas; runs grouped with their child runs; the run inspector's canvas and detail side by side. No API change. | With `make dev` in `LLM_MODE=fake`: every area is reached from the left menu and from ⌘K; at 1440×900 the agent's and the application's Build tab fill the viewport without the page scrolling; choosing a problem in the problems bar selects its node; selecting an event in the run inspector shows its detail without scrolling; a workflow run in the runs list expands to its child runs and each opens in the inspector; slice 8's UI check passes again on the new layout. No file under `services/` or `packages/` changes. | Planned ([plan](#slice-9-plan)) |
| 10 | **Reasoning and streaming** ([decisions/0019](decisions/0019-reasoning-and-streaming.md)). `model.reasoning` (effort or token budget) on agents and agent steps, sent through LiteLLM; reasoning tokens, summary and full text on `model_call` events; the agent-step loop streams, with unstored `delta` events on the run's SSE stream (a workflow run's carries its child runs'); live model calls and reasoning in the playground and run inspector; Reasoning in the builder's inspector. | In `LLM_MODE=fake`, an agent built in the UI with `reasoning: {effort: medium}` on its agent step runs in the playground: the call's reasoning and text arrive live in the inspector before its `model_call` event, which then shows reasoning tokens, the summary and the full text on **Show full reasoning**; replaying the run shows the same call finished. A consuming system reading `GET /runs/{id}/events` on a workflow run receives its child runs' deltas and then the validated output. A test shows each turn's message, with the thinking the library kept, sent back on the next. Saving a draft with `budget_tokens` ≥ `max_tokens` or `params.reasoning_effort` is an error; with `MODEL_STREAMING=false` the same run succeeds without deltas. | In progress: built ahead of slice 9, 15 December 2026; API check passes (`scripts.streaming_demo`), UI check by hand next ([plan](#slice-10-plan)) |
| 11 | **Memory tools** ([decisions/0020](decisions/0020-memory-tools.md)). Runtime tools `recall_memory` (search the scope mid-task) and `remember` (write a lesson or fact) on agent steps, opted into by the memory policy; `remember` finds the same lesson by `same_as`, normalised-text hash or trigram similarity (migration `0009_memory_tools`), counts distinct cases, refuses support from a run that was given the item, and saves candidates that activate after `activate_after` cases or a reviewer's approval; `include_candidates` for unverified recall; `memory_read` query and `memory_write` shapes; memory tool calls in the run inspector, agent-written lessons in Memory and Review, memory tools in the builder; episode fixes (`validation_passed`, `changed_result`). | In `LLM_MODE=fake`, an agent built in the UI with both memory tools on runs in the playground on three inputs that share task keys but are different cases: the first run's `remember` saves a candidate, the second and third add support, and after the third it is `active`; a fourth run's `recall_memory` returns it and the output cites it in `memory_used`, and that run's `remember` of the same lesson is `already_known` (`given_to_this_run`). Re-running the first input adds no support (`same_case`); a near-identical wording is counted as support and shown as a proposed wording in Review; a text with an email is `rejected`. A memory `off` run is offered neither tool; a `frozen` eval run is offered only `recall_memory`, reads the snapshot and writes nothing. Two runs remembering the same new lesson at once leave one item. Each call shows in the run inspector with its result. | In progress: parts 1–6 built ahead of slices 9 and 10 (15 December 2026); API check passes (`scripts.memory_tools_demo`), UI check by hand next ([plan](#slice-11-plan)) |
| 12 | **Images.** Agent steps show the images in their inputs to the model, as `image_url` parts through the proxy, with checks and limits; `POST /blobs` sniffs image types and `GET /blobs/{id}`; images on `model_call` events; thumbnails in file pickers and the run inspector ([decisions/0017](decisions/0017-images-to-the-model.md)). | In `LLM_MODE=fake`, an agent built in the UI whose input contract has two image fields runs in the playground on two uploaded PNGs: its `model_call` events list both images with their paths, the inspector shows them as thumbnails, and a test shows both reached the model as labelled `image_url` parts, also inside a `for_each` step over a list of images. A wrong checksum, a mislabelled file, an oversize image and too many images each fail the step with `image_invalid`. | Planned ([plan](#slice-12-plan)) |
| 13 | **Reference application proof.** ER appeal agents (reader, diagnosis, service, MAR) built through the UI from tools and skills on a synthetic eval set of ~30 cases, composed in the `appeal` application's workflow. | No core code change was needed to build the second and later agents or the `appeal` workflow; memory `frozen` beats memory `off` on the held-out cases on at least one of: F1, tool calls, tokens. | Planned ([plan](#slice-13-plan)) |

## Slice 8 plan

Proposed 14 December 2026, to be agreed before any slice 8 code. Spec: [09-applications.md](09-applications.md),
[decisions/0016](decisions/0016-application-workflows.md). Runs entirely in `LLM_MODE=fake`.

1. **Contracts and data.** `platform_core.definitions.applications` (`ApplicationDefinition`, workflow steps whose
   agent steps pin a version) matching `application-definition.schema.json`; run model gains workflow and child
   runs; both examples added to the contract test manifest. Migration `0007_application_versions`, including the
   data step that turns each existing application's pinned agents into a live `0.1.0` with one agent step each.
2. **Authoring.** Workflow validation in `authoring/validation`, reusing reference scope and type fit: `after`
   names earlier steps only, each agent is used by one step at a published version its feedback policy fits,
   references reach only `$input` and ancestor steps, inputs fit the pinned version's input contract, the output
   mapping fits `output_schema`. The save returns per-step references as for agents. Publishing reuses version
   proposal and contract-change rules. API: draft read/save, changes, publish, versions, make live (which writes
   `application_agents` from the agent steps); the link endpoint is removed. Slice 7's application tests build a
   one-step workflow and publish it.
3. **Runtime.** A workflow graph builder in `platform_core.runtime`: one node per step, edges from `after`
   (several incoming edges join), `for_each` through the existing fan-out. Agent-step nodes start child runs and
   execute them in the same worker, idempotent on (parent run, step, element) so a resumed workflow reuses child
   runs that succeeded; cancel reaches child runs. `POST /applications/{app}/runs` takes `{input, case_key}` and
   starts a workflow run (the `{agent, …}` form goes); `GET /runs/{id}` returns `children`.
4. **UI.** The builder canvas generalised to draw edges from `after` (agents still draw their linear list);
   the application opens in Build like an agent: palette of published agents and tools, inspector reusing inputs
   and reference pickers plus version, memory mode and feedback policy for agent steps, JSON view; Contract tab;
   Versions tab and Publish dialog. The Agents tab and Link dialog are removed. Run inspector: workflow canvas,
   child-run drill-in with a breadcrumb, child runs as bars in the Timeline.
5. **Copy** ([03-agents.md](03-agents.md#versions-drafts-and-publishing),
   [09-applications.md](09-applications.md#versions-drafts-and-publishing)). Added 14 December 2026.
   `POST /agents/{name}/copy` and `POST /applications/{app}/copy`: create the agent or
   application and save its draft from the source's newest version (agents) or live version (applications), or the
   source's draft when there is none, renamed, with `version: "draft"` and, for agents, no `eval_gate`; nothing else
   is copied. UI: **Copy** in the agent drawer and the application header opens the Copy dialog, then the copy in
   Build. Tests: each source case (version, live, draft only), `eval_gate` dropped, `409 name_taken`, the copy's
   memory and versions empty.
6. **Delete and rename** ([03-agents.md](03-agents.md#versions-drafts-and-publishing),
   [09-applications.md](09-applications.md#versions-drafts-and-publishing)). Added 14 December 2026.
   Migration `0008_archive` (`applications.archived_at`, partial unique indexes on names). `DELETE /agents/{name}`
   and `DELETE /applications/{app}` stamp `archived_at`; deleting an agent is refused while a non-archived
   application's live version runs it. `PATCH /agents/{name}` renames, refused while any non-archived application's
   draft or version uses the agent; the draft takes the new name. Every lookup of an agent or application by name
   skips archived rows (make-live pin resolution and application links included), and archived applications no
   longer count as using an agent. UI: **Rename** and **Delete** in the agent drawer, **Delete** in the application
   header, with the dialogs in [10-ui.md](10-ui.md#rename-and-delete-dialogs). Tests: delete frees the name and
   keeps runs readable; delete refused while live, allowed after the application is deleted; make-live of a
   version pinning a deleted agent refused; rename moves draft, versions and memory and is refused while in use.
7. **Rename applications** ([09-applications.md](09-applications.md#versions-drafts-and-publishing)). Added
   14 December 2026. `PATCH /applications/{app}` `{name}`: renames the row and re-saves the draft under the new
   name, `409 name_taken` on a non-archived clash; no in-use check (runs, memory and feedback point at the id).
   UI: **Rename** in the application header reuses the rename dialog with the warning about consuming systems.
   Tests: draft takes the new name, versions keep theirs; runs, memory and feedback reachable under the new name;
   old name `404`; `409 name_taken`; a name freed by delete can be taken.
8. **Run from the UI** ([10-ui.md](10-ui.md#run-dialog)). Added 14 December 2026. No API change: the dialog calls
   `POST /applications/{app}/runs`. **Run** in the application header opens the Run dialog (input form from the
   live version's `input_schema`, reusing the playground's form; case key prefilled), then the run in the
   inspector; disabled with a reason without a live version or when paused. Tests: the form posts `{input,
   case_key}` and navigates to the run; disabled states.
9. **Check.** `uv run python -m scripts.workflow_demo` reproduces the "done when" through the API, on a private
   stack (a scratch database, its own API on port 8100 and workers it can kill; `make dev` is not touched): the PDF
   split and read by two tool steps feeding `sample.coder` and its copy `sample.auditor` in parallel, published as
   `0.1.0`; the two child runs overlap; feedback for the coder makes corrections in its scope only; after `0.2.0`,
   making `0.1.0` live makes new runs use it; a worker killed during a 40-case `for_each` workflow, after a child
   run succeeded, is replaced and the workflow finishes without re-running it. Passed 14 December 2026. The UI
   part, including Run and Rename, is checked by hand in the browser.

## Slice 9 plan

Proposed 15 December 2026, to be agreed before any slice 9 code. Spec: [10-ui.md](10-ui.md),
[decisions/0018](decisions/0018-ui-workspace.md); mockup reviewed the same day. Web only: no API, database or
contract change. Starts when slice 8's check has passed (its UI part is checked by hand on the current layout
first). Comes before reasoning, streaming and images so their live calls and thumbnails are built into the new run
inspector and file pickers.

1. **Shell.** `app/shell/`: the left menu (groups, counts, active area, user and database status at its foot), its
   icon form on object pages, stacking at phone width; the studio switch, `StudioPage` and segment switches go.
   Routes: `/agents`, `/agents/:name`, `/tools`, `/applications`, `/applications/:name` (replacing `?app=`, with a
   redirect from the old form), `/runs`, `/runs/:id`. **Jump to** (⌘K) in its own area: searches agents,
   applications and tools from the lists the app already fetches, opens a pasted run id, and runs **New agent**,
   **New application**.
2. **Shared parts** in `web/src/ui/`: object page (breadcrumb, sticky header, `⋯` menu, tabs, full-height body);
   list page header (eyebrow, serif title, actions); activity tile; problems bar. Light canvas tokens in
   `styles/tokens.css`; the dark canvas styles go.
3. **Agents list.** Activity tiles in place of the run spotlight (last or running run, drafts with problems, lessons
   to review); published agents as cards, drafts as rows; the Cards · Table switch. The drawer stays.
4. **Agent page.** The builder on the object page; Build at full height with a collapsible palette, the problems bar
   and an inspector that follows the selection (step settings, a closed Limits section, links to whole-agent
   settings at its foot). The other tabs keep their content.
5. **Applications.** The list as a table with activity tiles; the application on its own object page reusing part 4's
   Build; **Show changes vs live** marking changed steps and listing the changes in the problems bar from
   `GET /applications/{app}/draft/changes`; **Waits for** in the inspector; output mapping and objective behind
   links at its foot.
6. **Runs.** Status chips with counts, day groups, relative times; a workflow run expands to its child runs from
   `GET /runs?parent_run_id=`.
7. **Run inspector.** Canvas and detail panel side by side, the compact timeline under them, event chips with counts;
   for a workflow run, the selected step's inputs, live events and child runs in the panel.
8. **Check.** Component tests for the menu and routes (old `?app=` redirect), Jump to, the problems bar selecting a
   node, the changes-vs-live marks, and the runs list expanding a workflow run. The "done when" is checked by hand in
   the browser with `make dev`, and `make lint && make test` pass.

## Slice 10 plan

Proposed 15 December 2026, to be agreed before any slice 10 code. Spec: [03-agents.md](03-agents.md#reasoning),
[08-runs-and-events.md](08-runs-and-events.md#streaming), [10-ui.md](10-ui.md#runs-and-the-run-inspector),
[decisions/0019](decisions/0019-reasoning-and-streaming.md). Built and checked in `LLM_MODE=fake`. Comes after the UI
workspace so its live calls are built into the new run inspector. Comes before images and the reference application so
those agents can use reasoning without breaking slice 13's "no core change" check. `langchain-litellm` 0.12 already
surfaces `reasoning_content`, and streams with usage. This slice relies on that and tests it rather than
re-implementing it. It sends signed `thinking_blocks` back only on routes it can place, not through `litellm_proxy/`
([open question 24](open-questions.md)); a test pins that behaviour.

1. **Contracts and settings.** `ModelSettings.reasoning` (`effort`, `budget_tokens`, `null` to turn off) and the
   step-over-agent rule (a step's `reasoning` replaces the agent's as a whole); `ModelCallData` gains
   `reasoning_tokens`, `reasoning_summary`, `reasoning_redacted`; setting `MODEL_STREAMING` (default `true`). Contract
   tests cover the new example fields. Save-time checks in `authoring/validation`: `budget_tokens` < `max_tokens`
   (error); `reasoning_effort` or `thinking` in `params` (error); `temperature` or `tool_choice` with `reasoning`
   (warning). The builder's inspector gets **Reasoning**.
2. **Factory.** `make_chat_model` sends `budget_tokens` as `thinking` and `effort` alone as `reasoning_effort`. It still
   accepts `params.reasoning_effort` so versions published earlier run unchanged.
3. **Reasoning capture.** The callback reads reasoning text from `reasoning_content`, reasoning tokens from
   `usage_metadata.output_token_details` (falling back to the proxy's `completion_tokens_details`), and redaction from
   `thinking_blocks`. The full text goes in the event payload and the first 2,000 characters in `reasoning_summary`.
   The context breakdown estimates replayed thinking under `history`. Fake mode returns reasoning text when the step
   asks for it.
4. **Streaming in the loop.** A `runtime/streaming/` area: the loop calls `astream` and adds the chunks together into
   the final `AIMessage`, with `ainvoke` when `MODEL_STREAMING=false`; a batcher collects reasoning, text and
   tool-argument fragments and flushes about every 150 ms, split under 8,000 bytes. The runtime gets a `publish`
   callable from the worker, so `core` stays free of the database. The worker sends with `pg_notify` on the run's
   channel and the parent run's. No deltas for eval runs.
5. **API.** The SSE stream tells delta payloads (JSON) from event wake-ups (a `seq`) and forwards deltas as
   `event: delta` with no `id`. `?after=` never returns them.
6. **UI.** Live model calls in the run inspector's detail panel and the playground trace (reasoning muted and
   labelled, visible text, tool calls as their arguments form, **Streaming** marker), replaced by the `model_call`
   event when it arrives; reasoning on model calls (tokens, summary, **Show full reasoning**, redacted or none);
   `aria-live` on the streaming text. The publish dialog's "until slice 11" note becomes slice 13.
7. **Check.** Tests for each part. They include:
   - a fake run whose recorded deltas join up to the final message's text and `submit_output` arguments
   - a workflow run's stream carrying a child run's deltas
   - a two-turn run whose second request carries turn 1's message unchanged, `thinking_blocks` included; and,
     through `ChatLiteLLM` with LiteLLM faked, that the proxy route keeps none
   - payload splitting
   - the save checks
   - `MODEL_STREAMING=false`

   `uv run python -m scripts.streaming_demo` reads a workflow run's SSE stream through the API as a consuming system
   would and prints deltas, then the validated output. The UI part is checked by hand.
8. **Proxy check** (not required for the slice's check; run it once the company proxy and Okta values are in `.env`,
   [open question 15](open-questions.md)). With `LLM_MODE=proxy`, run the slice's demo agent (an agent step that
   calls at least one tool before `submit_output`, so there are two or more turns) once with a **Claude** model and
   once with a **GPT reasoning model** from the proxy's list. Record what happened in this plan and in
   [03-agents.md](03-agents.md#reasoning). Then answer open question 15's reasoning part.

   | # | Check | Claude: expected | GPT: expected |
   |---|---|---|---|
   | 1 | `reasoning: {effort: medium}` runs to `submit_output` | Passes | Passes |
   | 2 | `model_call` has `reasoning_tokens` > 0 | Yes | Yes |
   | 3 | Reasoning text: `reasoning_summary` set, **Show full reasoning** loads, reasoning streams live | Yes | Only if the proxy serves the model through OpenAI's Responses API; otherwise none, and the inspector says so |
   | 4 | Turn 2 (after a tool call) is accepted with reasoning on | The library sends no thinking back through the proxy: passes only if the proxy copes ([open question 24](open-questions.md)) | Responses API: reasoning items carried; Chat Completions: nothing to send |
   | 5 | `reasoning: {budget_tokens: 4000}` with `max_tokens: 16000` | Passes | Dropped or refused, depending on the proxy's `drop_params` |
   | 6 | `temperature: 0` with reasoning (the save warning) | Refused by the provider | Refused by the provider |
   | 7 | Deltas arrive for text and `submit_output` arguments | Yes | Yes |
   | 8 | `tokens_in`, `tokens_out` and `cost_usd` present under streaming, and the same as with `MODEL_STREAMING=false` | Yes | Yes |

   Where a result differs from what is expected, change the spec before the code: rows 3 and 5 decide whether
   `budget_tokens` needs a save-time warning and whether GPT reasoning text needs a proxy setting.

## Slice 11 plan

Proposed 15 December 2026, to be agreed before any slice 11 code. Spec: [06-memory.md](06-memory.md#memory-tools-during-a-task),
[decisions/0020](decisions/0020-memory-tools.md). Built and checked in `LLM_MODE=fake`. Comes after reasoning and
streaming so memory tool calls show in the new live inspector, and before images and the reference application so
those agents can turn the tools on without breaking slice 13's "no core change" check. `load_memory` does not change
([open question 23](open-questions.md)).

1. **Contracts and migration.** `MemoryPolicy` gains `recall_tool` and `remember_tool`; the memory item gains
   `written_by: agent` and `LessonBody` (`producer_step`, `proposed_texts`); events gain `query` on `memory_read` and
   the `memory_write` shape. Pydantic models follow the schemas; the reader example
   ([agent-reader.json](contracts/examples/agent-reader.json)) turns both tools on, and the contract tests cover it. Core `memory/` gets text normalising and `text_hash`. Migration `0009_memory_tools`: `pg_trgm`,
   `memories.text_hash` (backfilled for lessons and facts), the trigram and hash indexes; upgrade, downgrade and
   upgrade again cleanly.
2. **Runtime.** A `runtime/memory_tools/` area: the two tool definitions, offered by memory mode and policy
   ([table](06-memory.md#when-they-are-offered)); caps per step and `for_each` element, answered with an error result;
   the preamble paragraph; the ids given to the run (preloaded, then each `recall_memory` result) kept in run state,
   so `validate_output` accepts recalled ids in `memory_used` and `remember` can refuse self-support. The runtime gets
   `recall` and `remember` callables from the worker, as it gets `load_memory`'s, so `core` stays free of the
   database. Memory tool calls don't count towards `max_tool_calls`. Fake mode calls them as
   [specified](06-memory.md#fake-mode).
3. **Database and worker.** `repositories/memory/search.py`: the `recall_memory` query (filters, candidates on request,
   ids to skip, rank, cap). `repositories/memory/remember.py`: the advisory lock on the scope, identifier check, match
   order (`same_as`, hash, similarity), the `already_known` rules, support and proposed wordings, new candidates, and
   activation (skipped while `flag` is set). The worker wires both into the run, grows `uses`, writes the
   `memory_read` and `memory_write` events, and in `frozen` mode searches the snapshot (with candidates when the
   policy asks). Episodes: `validation_passed` from the run's last `validation` event and `changed_result` from
   whether the retried output differed, instead of constants.
4. **API.** `written_by` filter on the memory lists; memory items serialise `written_by`, `case_count` and the
   proposed wordings.
5. **UI.** The builder's agent **Memory** settings: **Search memory during a task** and **Write lessons during a
   task**, with their caps, similarity, `activate_after` and **Include unverified lessons**. Memory and Review tabs:
   an **Agent** marker and filter, cases, the runs that wrote and supported an item, proposed wordings with **Use this
   wording**. Run inspector: `recall_memory` calls with their query and items, `remember` calls with text, result,
   reason and the matching item.
6. **Check.** Tests for each part, including:
   - the dedupe order and each `already_known` reason, and similarity just under and over the threshold
   - distinct cases: the same `case_key` twice adds one support
   - activation at `activate_after`, never while `flag` is set, and only by a reviewer with `activate_after: 0`
   - two concurrent `remember` calls of a new text leaving one item
   - caps per step and per `for_each` element
   - offering by memory mode, and a `frozen` eval run that writes nothing
   - recalled ids kept in `memory_used`; ids neither loaded nor recalled dropped
   - the episode fixes

   `uv run python -m scripts.memory_tools_demo` reproduces the "done when" through the API, on a private agent. The UI
   part is checked by hand.

## Slice 12 plan

Proposed 15 December 2026, to be agreed before any slice 12 code. Was slice 9 until the UI workspace was put first,
then slice 10 until reasoning and streaming were put before it, then slice 11 until memory tools were. Spec: [03-agents.md](03-agents.md#images),
[04-tools.md](04-tools.md), [decisions/0017](decisions/0017-images-to-the-model.md). Built and checked in
`LLM_MODE=fake`; it comes before the reference application so that slice's "no core change" check still holds if
its agents use images.

1. **Core: images in the context.** A `runtime/images/` area: find image references in a value with their paths;
   load and check one (checksum, file signature, `IMAGE_MAX_BYTES`); turn checked images into labelled
   `image_url` content parts. The step context adds them to the first message after the inputs' JSON and enforces
   `IMAGE_MAX_COUNT`; `image_invalid` step failure. Settings `IMAGE_MAX_BYTES`, `IMAGE_MAX_COUNT`. Fake mode and
   the context breakdown read text parts from list content and count image parts.
2. **Events.** `model_call` gains `images` and the `images` breakdown section; the run-event contract and its
   pydantic model follow.
3. **API.** `POST /blobs` sniffs PNG, JPEG, WebP and GIF from the bytes; `GET /blobs/{id}` returns the bytes with
   the stored `mime`.
4. **UI.** Image thumbnails in file pickers; in the run inspector's detail panel, the images a model call saw
   (path, click to open) and image references in inputs, tool results and outputs; the `images` segment in the
   context breakdown.
5. **Check.** Tests for each part, including fake-mode runs that record the messages given to the model and find
   the images as labelled `image_url` parts (plain step and `for_each`), and the four failure cases.
   `uv run python -m scripts.image_demo` uploads two synthetic PNGs (made with the standard library) and runs the
   agent through the API. The UI part is checked by hand.
   When the proxy is available ([open question 15](open-questions.md)), one run with an image-capable model; not
   required for the check.

## Slice 13 plan

Agreed 14 December 2026 as the slice 8 plan, before application workflows were added; renumbered, with the agents
now composed in a workflow, again on 15 December 2026 when images became slice 9, and once more the same day when the UI workspace became slice 9 (images 10, this slice 11), and again when reasoning and
streaming became slice 10 (images 11, this slice 12), and again when memory tools became slice 11 (images 12, this
slice 13). Slice 7's check was verified the same day (lint, tests, and the
application demo: corrections land in `sample_claims` only; a second application linked to the same agent sees none).

**Needs the LiteLLM proxy.** The fake model's answers don't depend on memory (it only cites it, and calls the
memory tools by rule), so "`frozen` beats `off`" can only be shown with a real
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
   - Skills and agents reader, diagnosis, service and MAR, built in the UI, and the `appeal` application's workflow
     that composes them ([example](contracts/examples/application-appeal.json)); a seed script reproduces them.
3. **Proof:**
   - No core change: `packages/core` and `services/` unchanged between publishing the second agent and publishing
     the `appeal` workflow.
   - Learning: run the 20 training cases through the `appeal` workflow, send final answers via the feedback API,
     approve the lessons; then eval the 10 held-out cases with memory `frozen` (application scope) and `off`, and
     compare F1, tool calls and tokens.

## After phase 1 (not scheduled)

Images created by tools during an agent step (`ctx.write_blob`, `render_page`; [0017](decisions/0017-images-to-the-model.md)),
conditional branches in agents and workflows, embeddings in memory recall, reflection step, S3 blob storage,
AgentCore or A2A deployment, retention jobs, SSO and roles. See [decisions/0013](decisions/0013-deferred-from-spec-v2.md).
