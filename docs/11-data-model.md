# 11. Data model (Postgres)

Managed by Alembic in `packages/db`. Every change is a migration; no manual DDL. IDs are text with a type prefix and a
ULID (`agt_01J…`). Timestamps are `timestamptz`. JSON columns are `jsonb`. "Immutable" means the API and repositories
refuse updates; a trigger enforces it for published rows.

## Ids

`<prefix>_<ulid>`: a 2–4 letter prefix naming the type, then a 26-character ULID (Crockford base32), so ids sort by
creation time. `platform_core.ids` generates them.

| Prefix | Type | Prefix | Type | Prefix | Type |
|---|---|---|---|---|---|
| `agt` | agent | `run` | run | `fbk` | feedback |
| `agv` | agent version | `evt` | run event | `evs` | eval set |
| `skl` | skill | `itm` | run item | `evc` | eval case |
| `skv` | skill version | `ses` | session | `evr` | eval run |
| `app` | application | `job` | job | `mem` | memory item |
| `apv` | application version | `blb` | blob | `doc` | document |
| `usr` | user | | | | |

The seeded phase-1 user is the exception: its id is `local`.

## Registry

| Table | Key columns | Notes |
|---|---|---|
| `tools` | `name`, `version`, `description`, `tags[]`, `side_effects`, `input_schema`, `output_schema`, `code_hash`, `status`, `code_changed_at`, `synced_at` | PK (`name`, `version`). Written only by registry sync. Rows are never deleted: a tool gone from code becomes `missing`. |
| `skills` | `id`, `name` (unique), `description`, `owner`, `created_at` | |
| `skill_versions` | `id`, `skill_id`, `version` (int), `status` (`draft`/`published`), `body`, `sha256`, `note`, `created_by`, `created_at`, `published_at` | Unique (`skill_id`, `version`); at most one draft per skill (partial unique index). Published rows can be neither updated nor deleted (trigger). |
| `agents` | `id`, `name`, `description`, `owner`, `created_at`, `archived_at` | `name` is unique among rows not archived (partial unique index), so a deleted agent's name can be reused. Rename changes `name`. |
| `agent_drafts` | `agent_id` (PK), `definition`, `definition_hash`, `updated_by`, `updated_at`, `validation` | One per agent. |
| `agent_versions` | `id`, `agent_id`, `version` (semver text), `definition`, `definition_hash`, `status` (`published`/`deprecated`), `published_by`, `published_at`, `note`, `gate_eval_run_id` | Unique (`agent_id`, `version`). Only `status` may change; any other update, and any delete, is refused (trigger). Tool versions resolved inside `definition`. `gate_eval_run_id` gets its foreign key in `0004_evals`. |
| `agent_version_tools` | `agent_version_id`, `tool_name`, `tool_version` | Derived at publish; answers "which agents use this tool". FK to `tools`. |
| `agent_version_skills` | `agent_version_id`, `skill_version_id` | Derived at publish. |

## Applications

| Table | Key columns |
|---|---|
| `applications` | `id`, `name` (unique among rows not archived), `description`, `status` (`active`/`paused`), `live_version_id`, `created_at`, `archived_at` (set by delete) |
| `application_drafts` | `application_id` (PK), `definition`, `definition_hash`, `updated_by`, `updated_at`, `validation` |
| `application_versions` | `id`, `application_id`, `version` (semver text), `definition`, `definition_hash`, `status` (`published`/`deprecated`), `published_by`, `published_at`, `note`. Unique (`application_id`, `version`). Only `status` may change; other updates and deletes are refused (trigger). |
| `application_agents` | `application_id`, `agent_id` (PK together), `pinned_version_id`, `memory_mode` (`on`/`off`), `feedback_policy` (null: agent defaults), `linked_at`, `updated_at`. The platform's record of an agent the application runs; owns the memory scope. Written from the live version's agent steps when a version goes live, never edited directly. |

## Runs and events

| Table | Key columns | Notes |
|---|---|---|
| `runs` | `id`, `agent_id` (null for `tool_test`), `tool_name`, `tool_version` (`tool_test` only; FK to `tools`), `agent_version_id` (null for draft), `definition_hash`, `definition_snapshot` (draft runs), `mode`, `application_id`, `application_version_id`, `parent_run_id`, `parent_step_id`, `item_index`, `case_key`, `session_id`, `memory_mode`, `input`, `output`, `status`, `error`, `usage`, `created_by`, `queued_at`, `started_at`, `ended_at` | Index (`application_id`, `case_key`, `ended_at`); index (`parent_run_id`). A check requires an agent, a tool, or an application version with no agent (workflow runs), by mode. |
| `run_items` | `run_id`, `item_id`, `collection`, `index`, `producer_step`, `item_index`, `memory_used[]` | One row per output item; written by `validate_output`. |
| `run_events` | `id`, `run_id`, `seq`, `parent_id`, `step_id`, `item_index`, `kind`, `ts`, `duration_ms`, `data`, `blob_ref`, `blob_sha256` | Unique (`run_id`, `seq`). Index on (`data->>'tool'`, `ts`) for `tool_call` events (catalog metrics). Partition by month later. |
| `sessions` | `id`, `agent_id`, `created_by`, `started_at`, `ended_at` | Playground sessions. |
| `jobs` | `id`, `kind`, `payload`, `status`, `attempts`, `max_attempts`, `run_after`, `locked_by`, `locked_until`, `last_error`, `created_at` | Index (`status`, `run_after`). |
| `blobs` | `id`, `uri`, `sha256`, `size`, `mime`, `created_at`, `ref_count` | Files and large payloads. |

LangGraph's checkpoint tables are created by `langgraph-checkpoint-postgres` in schema `checkpoints`, outside Alembic.

## Memory and feedback

| Table | Key columns | Notes |
|---|---|---|
| `memories` | `id`, `scope_kind` (`playground`/`application`), `agent_id`, `application_id`, `kind`, `status`, `text`, `body`, `keys`, `signature`, `case_key`, `case_count`, `confidence`, `helped`, `hurt`, `uses`, `provenance`, `agent_version`, `skill_versions`, `text_hash`, `created_at`, `updated_at`, `expires_at`, `tsv` (generated) | GIN on `tsv` (`simple` config) and `keys`; GIN trigram (`gin_trgm_ops`) on `text`. Index (`agent_id`, `application_id`, `kind`, `signature`); index (`agent_id`, `application_id`, `text_hash`). `case_key` on corrections, `case_count` on promoted and agent-written lessons. `text_hash` is the sha256 of the normalised text ([06-memory.md](06-memory.md#remembertext-kind-same_as)). `embedding vector(n)` added in a later migration. |
| `episodes` | `memory_id` (PK, FK), `run_id`, `case_key`, `review_status`, `review_due_at`, `outcome_counts` | Extends `memories` where `kind = 'episode'`. |
| `feedback` | `id`, `application_id` (null for playground), `agent_id`, `case_key`, `run_id`, `revision`, `final_answer`, `mapped_answer`, `source`, `status`, `error`, `received_at`, `processed_at` | Unique (`run_id`, `revision`). |
| `feedback_items` | `feedback_id`, `run_id`, `item_id` (null for missed), `collection`, `outcome`, `changed_fields`, `final_value` | |
| `memory_reviews` | `memory_id`, `action` (`approve`/`retire`/`edit`/`address`), `by`, `note`, `at` | Audit of human actions on memory. |

## Evaluation

| Table | Key columns |
|---|---|
| `eval_sets` | `id`, `agent_id`, `name` (unique per agent), `description`, `scoring`, `created_by`, `created_at` |
| `eval_cases` | `id`, `revision` (PK together), `eval_set_id`, `input`, `expected`, `tags[]`, `source`, `source_ref`, `created_by`, `created_at`, `archived_at` |
| `eval_runs` | `id`, `eval_set_id`, `agent_id`, `agent_version_id`, `definition_hash`, `memory_mode`, `memory_snapshot`, `skills`, `concurrency`, `status`, `summary`, `created_by`, `created_at`, `ended_at` |
| `eval_results` | `eval_run_id`, `eval_case_id`, `case_revision`, `run_id`, `released_at`, `score`, `metrics`, `diff`, `passed`, `scored_at` |

## Users

| Table | Key columns |
|---|---|
| `users` | `id`, `email`, `name`, `created_at` (phase 1 has one seeded user, `local`) |

There is no authentication in phase 1 ([12-api.md](12-api.md#auth)).

## First migrations

1. `0001_registry`: `users`, `tools`, `skills`, `skill_versions`, `agents`, `agent_drafts`, `agent_versions`, link tables.
2. `0002_runs`: `sessions`, `runs`, `run_items`, `run_events`, `jobs`, `blobs`; `tools.code_changed_at`. Arrives in
   slice 2, for `tool_test` runs and uploads.
3. `0003_publish_notes`: `agent_versions.note`, covered by the immutability trigger. Arrives in slice 3.
4. `0004_evals`: eval tables.
5. `0005_memory`: `memories`, `episodes`, `memory_reviews`, `feedback`, `feedback_items` (playground feedback needs
   them in slice 6).
6. `0006_applications`: `applications`, `application_agents`; FKs from `memories`, `feedback` and `runs` to
   `applications`; index (`application_id`, `received_at`) on `feedback`. Arrives in slice 7.
7. `0007_application_versions`: `application_drafts`, `application_versions` (with the immutability trigger),
   `applications.live_version_id`; `runs.application_version_id`, `parent_run_id`, `parent_step_id`, `item_index`
   and the widened check; a data step that gives each existing application version `0.1.0` with one agent step
   per pinned agent (contracts built from the agents'), and makes it live. Arrives in slice 8.
8. `0008_archive`: `applications.archived_at`; the unique constraints on `agents.name` and `applications.name`
   become partial unique indexes over rows whose `archived_at` is null. Arrives in slice 8 (delete).
9. `0009_memory_tools`: the `pg_trgm` extension; `memories.text_hash`, backfilled for existing lessons and facts; the
   trigram index on `memories.text` and the index on `text_hash`. Arrives in slice 11.
