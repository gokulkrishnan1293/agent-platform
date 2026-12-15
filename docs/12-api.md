# 12. HTTP API

FastAPI in `services/api`. JSON bodies validated with the pydantic models from `platform_core.definitions`. Errors use
one shape: `{"error": {"code", "message", "details"}}`. Long work returns `202` with an id; the result is fetched or
streamed. OpenAPI is generated and the UI's API client is generated from it.

## Registry

| Method | Path | Does |
|---|---|---|
| GET | `/models` | Models the LiteLLM proxy lists (cached 5 min); `available: false` with a reason if the proxy can't be reached |
| GET | `/tools` | Catalog: one row per tool name, its versions, tags, status, agents using it, calls in 7 days, p50 duration, error rate, `degraded` |
| GET | `/tools/{name}` | Every version with schemas, `code_hash`, `code_changed_at`, agents using it, and the last 20 calls |
| POST | `/tools/{name}/{version}/test` | "Try it": body `{input}`; runs the tool as a `tool_test` run in the request → `200 {run_id, status, output, error, duration_ms}` (an exception to "long work returns 202": tool calls are short) |
| GET, POST | `/skills` | List, create |
| GET | `/skills/{name}/versions` · `/skills/{name}/versions/{v}` | Versions, one version |
| PUT | `/skills/{name}/draft` | Save the draft body |
| POST | `/skills/{name}/draft/publish` | Freeze the draft as the next version |
| GET | `/skills/{name}/diff?from=&to=` | Diff two versions |
| GET, POST | `/agents` | List, create (creates an empty draft) |
| GET | `/agents/{name}` | Agent with draft summary and versions |
| PATCH | `/agents/{name}` | Rename: `{name}` → the agent under its new name. `409 name_taken`; `409 agent_in_use` while an application's draft or version uses it |
| DELETE | `/agents/{name}` | Delete (archive) → `204`. `409 agent_in_use` with the applications whose live version runs it in `details` |
| GET, PUT | `/agents/{name}/draft` | Read, save. Both return the definition and its validation: problems per step and field, and the typed references each step may use. A save stores the draft even when it has problems |
| POST | `/agents/{name}/draft/from-version` | Replace the draft with a copy of a version |
| POST | `/agents/{name}/copy` | New agent from this one: `{name, description?}` → `201` the new agent; its draft is this agent's newest version (or draft) without `eval_gate` ([03-agents.md](03-agents.md#versions-drafts-and-publishing)). `409 name_taken` |
| GET | `/agents/{name}/draft/changes` | What publishing would do: changes against the latest version, proposed version, problems that block it |
| POST | `/agents/{name}/draft/publish` | Publish; body: version number, note, `ungated` (required `true` when the agent has no gate). Refused with `gate_not_met` when the gate is not met → `201`, or `409 publish_refused` with one problem per reason in `details` |
| GET | `/agents/{name}/versions/{v}` | One version |
| POST | `/agents/{name}/versions/{v}/deprecate` | Deprecate |
| GET | `/agents/{name}/graph?version=` | Compiled graph for drawing (nodes, edges, locked flags). The builder draws its canvas from the definition |
| POST | `/schemas/validate` | Check a sample against a JSON Schema: body `{json_schema, instance}` → `{schema_valid, valid, issues[{path, message}]}` (the Contract tab's live check) |

## Runs

| Method | Path | Does |
|---|---|---|
| POST | `/runs` | Start a run: `{agent, version or "draft", input, mode: "playground", session_id?, memory_mode?}` → `202 {run_id}` |
| GET | `/runs` · `/runs/{id}` | List with filters (`parent_run_id`; top-level runs only by default); one run with output, usage, items, and `children` for a workflow run |
| GET | `/runs/{id}/events` | SSE with `Last-Event-ID` support and a final `done` event, plus unstored, provisional `delta` events while a model call streams (a workflow run's stream carries its child runs' deltas; [08-runs-and-events.md](08-runs-and-events.md#streaming)). Use `?after=seq` for up to 250 JSON events (never deltas) |
| GET | `/runs/{id}/events/{event_id}/payload` | Full event data, including checksummed payloads stored outside Postgres |
| POST | `/runs/{id}/cancel` | Request cancellation by the worker; cancelling a workflow run cancels its child runs |
| POST | `/sessions` · `DELETE /sessions/{id}` | Create with `{agent}` or end a playground session. Existing traces remain available |
| POST | `/blobs` | Upload a file (multipart, field `file`) → `201` blob reference `{blob_id, sha256, mime, size}` for use in an input. PNG, JPEG, WebP and GIF are recognised from the bytes and get that `mime` whatever the upload says; other files keep the upload's content type |
| GET | `/blobs/{id}` | The blob's bytes with its stored `mime` (image previews in the UI); `404` when unknown |

## Memory

| Method | Path | Does |
|---|---|---|
| GET | `/agents/{name}/memory` | Playground memory, filterable by kind, status and `written_by` (`agent` for lessons the agent wrote with `remember`); `GET /memory/{id}` for one item with provenance and reviews |
| GET | `/applications/{app}/agents/{name}/memory` | Application memory, filterable like the playground's |
| POST | `/memory/{id}/approve` · `/retire` · `/address` | Reviewer actions |
| PATCH | `/memory/{id}` | Edit text of a lesson or fact (also how a reviewer adopts one of its proposed wordings) |
| POST | `/memory` | Write a lesson or fact by hand: `{agent, application?, kind, text, keys?}`; with `application`, into that application's scope (a live version must have run the agent). `422 identifier_found` if the text fails the identifier check |
| POST | `/agents/{name}/memory/reset` | Clear playground memory |

## Evaluation

| Method | Path | Does |
|---|---|---|
| GET, POST | `/agents/{name}/eval-sets` | List, create |
| GET, PUT | `/eval-sets/{id}` | Read, update scoring |
| GET, POST | `/eval-sets/{id}/cases` | List, add (single or JSONL upload) |
| PUT, DELETE | `/eval-cases/{id}` | New revision, archive |
| POST | `/runs/{id}/to-eval-case` | Save a run (with corrected output) as a case |
| POST | `/eval-runs` | Start: `{eval_set, version or "draft", memory_mode, concurrency?}` → `202 {eval_run_id}` |
| GET | `/eval-sets/{id}/eval-runs` | Eval runs on a set, newest first |
| GET | `/agents/{name}/gate` | The draft's gate check: gating eval run, each metric against its minimum and the published baseline, `passed` |
| GET | `/eval-runs/{id}` · `/eval-runs/compare?a=&b=` | Results, comparison |

## Applications and feedback

| Method | Path | Does |
|---|---|---|
| GET, POST | `/applications` · GET, PUT `/applications/{app}` | List, create `{name, description}` (creates an empty draft), read (with live version, draft summary, the agents the live version runs with their pins, policies and candidates to review), update `{description, status}` |
| GET, PUT | `/applications/{app}/draft` | Read, save the definition. Both return it with its validation: problems per step and field, and the typed references each step may use. A save stores the draft even when it has problems |
| POST | `/applications/{app}/draft/from-version` | Replace the draft with a copy of a version |
| PATCH | `/applications/{app}` | Rename: `{name}` → the application under its new name. `409 name_taken`. The old name gets `404 application_not_found` afterwards |
| DELETE | `/applications/{app}` | Delete (archive) → `204`; later calls for it get `404 application_not_found` ([09-applications.md](09-applications.md#versions-drafts-and-publishing)) |
| POST | `/applications/{app}/copy` | New application from this one: `{name, description?}` → `201` the new application; its draft is this application's live version (or draft) ([09-applications.md](09-applications.md#versions-drafts-and-publishing)). `409 name_taken` |
| GET | `/applications/{app}/draft/changes` | What publishing would do: changes against the live version, proposed version, problems that block it |
| POST | `/applications/{app}/draft/publish` | Publish: `{version, note, ungated: true, make_live?}` (`make_live` defaults to `true`) → `201`, or `409 publish_refused` with one problem per reason |
| GET | `/applications/{app}/versions` · `/applications/{app}/versions/{v}` | Versions, newest first, marking the live one; one version |
| POST | `/applications/{app}/versions/{v}/make-live` | Make a published version live (also rollback); its agent steps' pins, memory modes and policies take effect. `409 version_deprecated`, `409 agent_version_missing` |
| POST | `/applications/{app}/runs` | Run the live version's workflow: `{input, case_key}` → `202 {run_id, application_version}`. `409 application_paused`, `409 no_live_version` |
| POST | `/applications/{app}/feedback` | Final answer for a case (feedback.schema.json#/$defs/request) → `202 {feedback_id, run_id, revision}`. `404 run_not_found` / `agent_not_linked`, `409 revision_conflict`, `422 invalid_final_answer` |
| GET | `/applications/{app}/feedback` | Recent feedback with outcome counts, and cases awaiting feedback |
| POST | `/runs/{id}/feedback` | Playground feedback: `{output}` in the agent's output contract → `202 {feedback_id}`. Slice 6. `409` for eval and `tool_test` runs or a run that did not succeed |
| GET | `/feedback/{id}` | Status, error, the mapped answer and per-item outcomes |

## Auth

The platform does not include an auth module. Authentication is Okta and is handled outside the API:

- **UI:** signs people in with Okta and sends the Okta token on every API call. This waits for the UI's Okta
  application details (open question #7). Until then the UI has no sign-in.
- **API:** runs behind the company's auth layer, which verifies the Okta token, both from the UI and from
  consuming systems, before a request reaches the API. The API checks no tokens itself and is never exposed
  without that layer.
- **Who did it:** the API records the acting user on drafts, publishes, approvals and feedback. In phase 1 that is
  the one seeded user `local`. Once the auth layer is in place, the user comes from the identity it passes on
  (a header or claim, still to be confirmed).
- No roles in phase 1. Okta is also used for the platform's own calls to the model proxy, which is separate
  (0003).
