# 12. HTTP API

FastAPI in `services/api`. JSON bodies validated with the pydantic models from `platform_core.definitions`. Errors use
one shape: `{"error": {"code", "message", "details"}}`. Long work returns `202` with an id; the result is fetched or
streamed. OpenAPI is generated and the UI's API client is generated from it.

## Registry

| Method | Path | Does |
|---|---|---|
| GET | `/models` | Models the LiteLLM proxy lists (cached 5 min); `available: false` with a reason if the proxy can't be reached |
| GET | `/tools` · `/tools/{name}` | Catalog; versions and usage |
| POST | `/tools/{name}/{version}/test` | "Try it": runs the tool as a `tool_test` run |
| GET, POST | `/skills` | List, create |
| GET | `/skills/{name}/versions` · `/skills/{name}/versions/{v}` | Versions, one version |
| PUT | `/skills/{name}/draft` | Save the draft body |
| POST | `/skills/{name}/draft/publish` | Freeze the draft as the next version |
| GET | `/skills/{name}/diff?from=&to=` | Diff two versions |
| GET, POST | `/agents` | List, create (creates an empty draft) |
| GET | `/agents/{name}` | Agent with draft summary and versions |
| GET, PUT | `/agents/{name}/draft` | Read, save (validates; returns errors per node) |
| POST | `/agents/{name}/draft/from-version` | Replace the draft with a copy of a version |
| POST | `/agents/{name}/draft/publish` | Publish (checks the gate); body: version number, note |
| GET | `/agents/{name}/versions/{v}` | One version |
| POST | `/agents/{name}/versions/{v}/deprecate` | Deprecate |
| GET | `/agents/{name}/graph?version=` | Compiled graph for drawing (nodes, edges, locked flags) |

## Runs

| Method | Path | Does |
|---|---|---|
| POST | `/runs` | Start a run: `{agent, version or "draft", input, mode: "playground", session_id?, memory_mode?}` → `202 {run_id}` |
| GET | `/runs` · `/runs/{id}` | List with filters; one run with output, usage, items |
| GET | `/runs/{id}/events` | SSE stream; `?after=seq` for paged reads |
| POST | `/runs/{id}/cancel` | Cancel |
| POST | `/sessions` · `DELETE /sessions/{id}` | Playground sessions |
| POST | `/blobs` | Upload a file → blob reference for use in an input |

## Memory

| Method | Path | Does |
|---|---|---|
| GET | `/agents/{name}/memory` | Playground memory, filterable by kind and status |
| GET | `/applications/{app}/agents/{name}/memory` | Application memory |
| POST | `/memory/{id}/approve` · `/retire` · `/address` | Reviewer actions |
| PATCH | `/memory/{id}` | Edit text of a lesson or fact |
| POST | `/memory` | Write a lesson or fact by hand into a scope |
| POST | `/agents/{name}/memory/reset` | Clear playground memory |

## Evaluation

| Method | Path | Does |
|---|---|---|
| GET, POST | `/agents/{name}/eval-sets` | List, create |
| GET, PUT | `/eval-sets/{id}` | Read, update scoring |
| GET, POST | `/eval-sets/{id}/cases` | List, add (single or JSONL upload) |
| PUT, DELETE | `/eval-cases/{id}` | New revision, archive |
| POST | `/runs/{id}/to-eval-case` | Save a run (with corrected output) as a case |
| POST | `/eval-runs` | Start: `{eval_set, version or "draft", memory_mode}` → `202` |
| GET | `/eval-runs/{id}` · `/eval-runs/compare?a=&b=` | Results, comparison |

## Applications and feedback

| Method | Path | Does |
|---|---|---|
| GET, POST | `/applications` · GET, PUT `/applications/{app}` | List, create, update |
| PUT | `/applications/{app}/agents/{name}` | Link or re-pin: `{version, memory_mode, feedback_policy}` |
| POST | `/applications/{app}/runs` | Run the pinned version: `{agent, input, case_key}` → `202` |
| POST | `/applications/{app}/feedback` | Final answer for a case → `202 {feedback_id}` |
| POST | `/runs/{id}/feedback` | Playground feedback: corrected output |
| GET | `/feedback/{id}` | Status and per-item outcomes |

## Auth

Okta for everyone ([0015](decisions/0015-auth-okta.md)). The API issues no tokens of its own.

- **People (UI):** Okta OIDC, authorization code with PKCE. The UI sends the Okta access token as a bearer token.
- **Consuming systems:** Okta client credentials. Each Okta client id is registered against one application in
  `api_clients` and can call only that application's run and feedback endpoints.
- **Checking a token:** the API verifies the signature against Okta's JWKS (cached), plus issuer, audience and
  expiry. A person's first request creates their `users` row.
- **Roles:** `admin`, `editor`, `viewer`, taken from the Okta groups claim. Which group maps to which role is
  configuration (`OKTA_ROLE_GROUPS`). A person in no mapped group gets 403.
- **Local development:** with `AUTH_MODE=dev` the API accepts a fixed dev admin user and does no token checks.
  It refuses to start in dev mode unless `ENV=local`.
