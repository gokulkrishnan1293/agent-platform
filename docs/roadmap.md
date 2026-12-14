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
| 8 | **Application workflows.** Application drafts and versions (migration `0007_application_versions`), live version and rollback; workflow of agent and tool steps with `after` (linear, parallel, join); workflow runs with child runs; the application opens in Build like an agent, with Contract and Versions tabs; workflow runs in the run inspector. | In `LLM_MODE=fake`, an application is built in the UI as a tool step feeding two parallel agent steps, joined by the output mapping, published as `0.1.0` and run through `POST /applications/{app}/runs`; the two child runs overlap in time, and the run opens in the inspector with each child run one click away. Feedback for one agent lands in that agent's scope only. After `0.2.0` is published, making `0.1.0` live again makes new runs use it. A worker killed mid-workflow resumes without re-running a child run that succeeded. | In progress: parts 1–8 built; part 9: API check passes, UI check by hand next ([plan](#slice-8-plan)) |
| 9 | **UI workspace** ([decisions/0018](decisions/0018-ui-workspace.md)). Left menu with Jump to (⌘K) in place of the studio switch; activity tiles on list pages; one object page for agents and applications, applications at `/applications/:name`; Build filling the viewport on a light canvas, with a problems bar and an inspector that follows the selection; changes against live on the application canvas; runs grouped with their child runs; the run inspector's canvas and detail side by side. No API change. | With `make dev` in `LLM_MODE=fake`: every area is reached from the left menu and from ⌘K; at 1440×900 the agent's and the application's Build tab fill the viewport without the page scrolling; choosing a problem in the problems bar selects its node; selecting an event in the run inspector shows its detail without scrolling; a workflow run in the runs list expands to its child runs and each opens in the inspector; slice 8's UI check passes again on the new layout. No file under `services/` or `packages/` changes. | Planned ([plan](#slice-9-plan)) |
| 10 | **Images.** Agent steps show the images in their inputs to the model, as `image_url` parts through the proxy, with checks and limits; `POST /blobs` sniffs image types and `GET /blobs/{id}`; images on `model_call` events; thumbnails in file pickers and the run inspector ([decisions/0017](decisions/0017-images-to-the-model.md)). | In `LLM_MODE=fake`, an agent built in the UI whose input contract has two image fields runs in the playground on two uploaded PNGs: its `model_call` events list both images with their paths, the inspector shows them as thumbnails, and a test shows both reached the model as labelled `image_url` parts, also inside a `for_each` step over a list of images. A wrong checksum, a mislabelled file, an oversize image and too many images each fail the step with `image_invalid`. | Planned ([plan](#slice-10-plan)) |
| 11 | **Reference application proof.** ER appeal agents (reader, diagnosis, service, MAR) built through the UI from tools and skills on a synthetic eval set of ~30 cases, composed in the `appeal` application's workflow. | No core code change was needed to build the second and later agents or the `appeal` workflow; memory `frozen` beats memory `off` on the held-out cases on at least one of: F1, tool calls, tokens. | Planned ([plan](#slice-11-plan)) |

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
first). Comes before images so that slice's thumbnails are built into the new run inspector and file pickers.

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

Proposed 15 December 2026, to be agreed before any slice 10 code. Was slice 9 until the UI workspace was put first. Spec: [03-agents.md](03-agents.md#images),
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

## Slice 11 plan

Agreed 14 December 2026 as the slice 8 plan, before application workflows were added; renumbered, with the agents
now composed in a workflow, again on 15 December 2026 when images became slice 9, and once more the same day when the UI workspace became slice 9 (images 10, this slice 11). Slice 7's check was verified the same day (lint, tests, and the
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
