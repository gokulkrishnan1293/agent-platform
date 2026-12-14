# 9. Applications

An application is a consumer of agents. In phase 1 it is deliberately small: it pins agent versions, owns those agents'
memory, and defines how its feedback is handled. Composing several agents into one flow is phase 2.
Contract: [contracts/feedback.schema.json](contracts/feedback.schema.json) (feedback request and policy).

## What an application holds

| Field | Meaning |
|---|---|
| `name`, `description` | Slug and text |
| `agents` | List of `{agent, pinned_version, memory_mode}`; memory mode is `on` by default |
| `feedback_policy` | Per pinned agent: how feedback is keyed, mapped, matched and compared |
| `status` | `active`, `paused` |

- Linking an agent creates an empty memory scope `app/<application>/agent/<agent>`. Only published (not
  deprecated) versions can be pinned. Memory mode is `on` or `off`; `frozen` is for eval runs.
- Upgrading the pinned version keeps the memory; items stay tagged with the version that wrote them.
- The UI shows, before an upgrade, the new version's eval results and offers an eval run on the application's own eval
  set, if it has one.
- Removing an agent from an application keeps its memory read-only until deleted explicitly. (Unlinking is not
  built yet; the memory browser already reads a scope whether or not the link exists.)
- A `paused` application refuses new runs with `409 application_paused`; feedback for its earlier runs still lands.

## Running

The consuming system calls `POST /applications/{app}/runs` with `{agent, input, case_key}`. The run uses the pinned
version, the link's memory mode and the application's memory scope (`mode: application`). Results are fetched with
`GET /runs/{id}` or streamed. `case_key` is required: it is how the final answer finds the run later.

## Feedback policy

```yaml
feedback_policy:
  diagnosis:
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
- A policy is checked against the pinned version when it is saved: every collection it names must be one of the
  version's item collections, every `producer_step` one of its steps, and the mapper a registered tool
  (`422 invalid_policy`, one problem per reason).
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
`GET /feedback/{id}` shows status and per-item outcomes.

- **Which run.** `run_id` if given (it must be a succeeded run of this agent in this application with that case key),
  otherwise the latest succeeded run for `(application, agent, case_key)`. None: `404 run_not_found`. An agent the
  application does not link: `404 agent_not_linked`.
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
