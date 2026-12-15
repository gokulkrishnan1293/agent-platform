# 9. Applications

An application is a consumer of agents, built like an agent: a **workflow** of agent steps and tool steps, edited in
the builder as a draft and published as immutable versions. Each agent step pins an agent version and sets that
agent's memory mode and feedback policy; the application owns those agents' memory.
Contracts: [contracts/application-definition.schema.json](contracts/application-definition.schema.json),
[contracts/feedback.schema.json](contracts/feedback.schema.json) (feedback request and policy).

## What an application holds

The `applications` row holds what is not versioned: `name`, `description`, `status` (`active`, `paused`) and the
**live version**. Everything else is in the definition, which has the same shape as an agent's where it can:

| Field | Meaning |
|---|---|
| `input_schema`, `output_schema` | The workflow's contracts: what a consuming system sends and gets back. |
| `steps` | Agent steps and tool steps (below); at least one to publish. An application that runs one agent is a one-step workflow. |
| `output` | What becomes the run output: one reference, or an object of references. |
| `limits` | `timeout_s` for a whole run. |

- An agent step **is** the link between the application and the agent: its `agent: {name, version}` is the pin,
  and it carries `memory_mode` (`on` by default, or `off`) and an optional `feedback_policy`. Only published (not
  deprecated) versions can be pinned. Memory mode `frozen` is for eval runs.
- The first live version with an agent in it gives that agent a memory scope `app/<application>/agent/<agent>`,
  empty at first. Upgrading the pinned version keeps the memory; items stay tagged with the version that wrote them.
- The UI shows, before an upgrade, the new version's eval results and offers an eval run on the application's own eval
  set, if it has one.
- An agent no longer in the live version keeps its memory read-only until deleted explicitly, and feedback for its
  earlier runs still lands.
- A `paused` application refuses new runs with `409 application_paused`; feedback for its earlier runs still lands.

## Versions, drafts and publishing

The same cycle as agents ([03-agents.md](03-agents.md#versions-drafts-and-publishing)), with these differences:

- Every application has one **draft**, created empty with the application. Every change, including re-pinning an
  agent or changing its memory mode or feedback policy, is a change to the draft; nothing reaches runs until a
  version is published.
- Saving validates and stores the draft even when it has problems, each naming its step and field. Errors block
  publishing.
- **Publishing** is ungated for now: each agent already passed its own gate when it was published. The request
  must say `ungated: true` ([open question 16](open-questions.md)). Version numbers follow the agent rule, on the
  workflow's contracts: the first is `0.1.0`, then a major bump when `input_schema` or `output_schema` changed
  incompatibly, otherwise a minor bump.
- Publishing makes the new version **live** unless the request says `make_live: false`. Any published version can
  be made live again later, which is how a change is rolled back. Runs always use the live version.
- **Copy** creates a new application whose draft is the source's live version (its draft when nothing is live)
  under the new name and description. Agent steps keep their pins, memory modes and feedback policies. The copy
  has no versions and no `application_agents` until it publishes, and its memory scope starts empty: memory,
  runs and feedback are never copied.
- **Rename** changes the application's name; its id, versions, runs, memory and feedback stay with it, and the
  draft takes the new name. Published versions keep the name they were published under inside their (immutable)
  definition; everything else shows the current name. Nothing in the platform refers to an application by name, so
  a rename is never refused for use, but consuming systems call `/applications/{app}/…` by name: after a rename the
  old name gets `404 application_not_found`. The new name must be free.
- **Delete** archives the application: it leaves lists and every lookup by name, so runs and feedback calls for it
  get `404 application_not_found`, and its name is free for a new application. Versions, runs, memory and feedback
  are kept, and its runs still open in the inspector. Its agents no longer count it as using them, so they can be
  deleted. There is no undelete in phase 1.
- When a version goes live, the platform's record of each agent it runs (`application_agents`) takes that step's
  pin, memory mode and feedback policy. Feedback reads that record, so feedback for older runs uses the live policy.
- An application created before workflows existed gets version `0.1.0` with one agent step per agent it pinned,
  each taking the run input's fields of the same name, all starting with the run; its contracts and output are
  built from the agents' contracts.

## Workflow

A workflow is a list of steps. Each step has an `id`, `inputs` (literals and references, the same syntax as agent
steps: `$input`, `$steps.<id>`, `$item`, `$index`) and optionally `for_each`, `max_concurrency` and
`on_item_error`, which behave as in agents ([03-agents.md](03-agents.md#for_each)).

| Step type | Does |
|---|---|
| `agent` | Runs a pinned agent version as a **child run**, with the step's inputs as the run input. The step's output is the child run's output. Carries `agent: {name, version}`, `memory_mode` and `feedback_policy`. |
| `tool` | Calls one tool, always (merge, reconcile, reshape). No model. Runs inside the workflow run. |

### Order: linear and parallel

`after` lists the steps a step waits for. Steps whose `after` steps have all succeeded start at once, so
independent steps run **in parallel**; a step that lists several steps **joins** them.

- `after` omitted: the previous step in the list. A workflow that never sets `after` is linear.
- `after: []`: the step starts with the run.
- Every step in `after` must come earlier in the list. The list order is therefore always a valid run order, and
  there are no cycles.
- A step may reference only `$input` and the steps it runs after, directly or through others.
- No conditions: every step runs on every case ([open question 5](open-questions.md)).

```yaml
steps:
  - { id: read,        type: agent, agent: { name: reader,    version: 1.0.0 }, after: [],     inputs: { document: $input.document } }
  - { id: diagnoses,   type: agent, agent: { name: diagnosis, version: 1.2.0 }, after: [read], inputs: { document_id: $steps.read.document_id } }
  - { id: services,    type: agent, agent: { name: service,   version: 0.3.0 }, after: [read], inputs: { document_id: $steps.read.document_id } }
  - { id: medications, type: agent, agent: { name: mar,       version: 0.2.0 }, after: [read], inputs: { document_id: $steps.read.document_id }, memory_mode: off }
output:
  diagnoses: $steps.diagnoses.diagnoses
  services: $steps.services.services
  medications: $steps.medications.medications
```

`read` runs first; the three steps after it run in parallel; the output joins them. A tool step listing all three in
`after` would join them in code instead (for example to reconcile services against medications).

### Rules checked on save

- Each agent is used by **at most one** agent step, so a case has one run per agent (or one per element, under
  `for_each`) and feedback finds it without ambiguity ([open question 17](open-questions.md)).
- The pinned version must exist and be published, and the step's feedback policy must fit it (below).
- The step's inputs must fit the pinned version's `input_schema`, and every reference must resolve to a field the
  source has: `$input` against the workflow's `input_schema`, `$steps.<id>` against that step's output (the pinned
  version's `output_schema`, or the tool's).
- `output` defaults to the output of the only step no other step runs after; with several such steps it is
  required. It must fit `output_schema`.
- The workflow's item collections, if `output_schema` declares any, are for display only; feedback and memory stay
  per agent.

## Running

The consuming system calls `POST /applications/{app}/runs` with `{input, case_key}`; the live version's workflow
runs. `case_key` is required: it is how the final answer finds the runs later. Results are fetched with
`GET /runs/{id}` or streamed from `GET /runs/{id}/events`. A consuming system that wants output early can read the
stream's `delta` events, which include its child runs' model output as it arrives. Deltas are provisional and
unvalidated; the run's output is validated, so a consumer that acts on deltas accepts what validation might still
refuse ([08-runs-and-events.md](08-runs-and-events.md#streaming)).

The UI starts the same run with **Run** in the application header ([10-ui.md](10-ui.md#run-dialog)). It is an
ordinary application run of the live version: it uses and writes the application's memory, and its episodes wait
for feedback under the case key given. There is no run of an application's draft
([open question 18](open-questions.md)).

A **workflow run** is a run with `mode: application`, the application version and no agent. In the worker it is a
LangGraph graph built from the steps, cached by `definition_hash`:

- An agent step starts a child run (`mode: application`, `parent_run_id`, `parent_step_id`, `item_index`) and
  executes it in the same worker. A child run is an ordinary agent run: the step's memory mode, the application's
  memory scope for that agent, its own events, items and episode.
- Child runs get the workflow's `case_key`; under `for_each` it becomes `<case_key>/<item_index>`.
- The workflow run's own events are `run_started`, `step_started` and `step_finished` (with `child_run_id` on agent
  steps), the tool calls of its tool steps, `validation` of its output, and `run_finished`. Usage is the sum of its
  own and its child runs'.
- A failed step fails the workflow run; steps still running are cancelled. `on_item_error: skip` applies within a
  `for_each` step as in agents.
- A retried workflow run resumes from its checkpoint. A child run that already succeeded is reused, not run again;
  one that was running resumes from its own checkpoint.
- Cancelling a workflow run cancels its running child runs.

## Feedback policy

Set on an agent step, for the agent it runs:

```yaml
feedback_policy:
  key: case_key                    # how feedback finds its run
  window_days: 30                  # after this, unanswered episodes become "unreviewed"
  mapper: { name: claire_final_to_diagnosis, version: "1" }   # optional tool: app format → agent output contract
  partial: false                   # true: only items present in the final answer count
  collections:
    diagnoses:
      match: [code]
      compare: { code_system: exact, evidence_page: exact }
      producer_step: find_diagnoses   # where "missed" items are charged
```

- The **mapper** is an ordinary tool. The consuming system sends its final answer in its own format; the mapper turns
  it into the agent's output contract. The final answer is the tool's input and its output is the mapped answer,
  stored with the feedback (`mapped_answer`). `version` is a major (newest matching version) or an exact semver.
  The feedback job checks the mapped answer against the output contract unless the feedback is partial. A final
  answer the mapper refuses (invalid input or output) fails the feedback with `mapping_failed` at once; other tool
  failures are retried. Without a mapper, the final answer must already match that contract; the API refuses one
  that does not with `422 invalid_final_answer` (unless partial).
- Without a policy, feedback uses the agent-level comparison settings, the agent's output contract and a 30-day
  window.
- A policy is checked against the step's pinned version when the draft is saved: every collection it names must be
  one of the version's item collections, every `producer_step` one of its steps, and the mapper a registered tool
  (an `invalid_policy` problem per reason, which blocks publishing).
- A sample mapper, `sample_final_to_findings`, maps `{final_codes: [{code, quote}]}` to the sample coder's
  `{findings: [{code, evidence}]}` (`scripts/application_demo.py`).
- `match` and `compare` use the same comparators as evals ([07-evaluation.md](07-evaluation.md)).
- The platform makes no assumption about who produces the final answer (a coder, another pipeline) or when.

## Feedback API

`POST /applications/{app}/feedback`

```json
{
  "agent": "diagnosis",
  "case_key": "APPEAL-2291",
  "revision": 1,
  "final_answer": { "...": "in the application's format, or the agent's output contract" },
  "source": "claire-frontend"
}
```

Returns `202` with `{feedback_id, run_id, revision}`. Processing is asynchronous ([06-memory.md](06-memory.md)).
Feedback is always per agent, also for agents that ran inside a workflow: the consuming system sends one request per
agent it has a final answer for. Under `for_each`, the case key is the child run's (`APPEAL-2291/3`).
`GET /feedback/{id}` shows status and per-item outcomes.

- **Which run.** `run_id` if given (it must be a succeeded run of this agent in this application with that case key),
  otherwise the latest succeeded run for `(application, agent, case_key)`. None: `404 run_not_found`. An agent no
  live version of the application has ever run: `404 agent_not_linked`.
- **Revisions.** Feedback is keyed by `(run, revision)`. The same revision sent again with the same content returns
  the same feedback id (idempotent); with other content it is refused with `409 revision_conflict`. A higher
  revision replaces a lower one's effects; a lower revision processed after a higher one is `superseded`.
- **Partial.** `partial` in the request overrides the policy's for that request.
- `GET /applications/{app}/feedback` lists recent feedback with outcome counts, and the cases still awaiting
  feedback (episodes in `awaiting_feedback`) with their due dates.

## Playground feedback

In the playground, "correct this output" sends the corrected output through the same pipeline, with the playground
scope and an implicit policy built from the agent's eval scoring config. This lets the whole learning loop be tested
in minutes.
