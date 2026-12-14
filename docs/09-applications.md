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

- Linking an agent creates an empty memory scope `app/<application>/agent/<agent>`.
- Upgrading the pinned version keeps the memory; items stay tagged with the version that wrote them.
- The UI shows, before an upgrade, the new version's eval results and offers an eval run on the application's own eval
  set, if it has one.
- Removing an agent from an application keeps its memory read-only until deleted explicitly.

## Running

The consuming system calls `POST /applications/{app}/runs` with `{agent, input, case_key}`. The run uses the pinned
version and the application's memory scope. Results are fetched with `GET /runs/{id}` or streamed.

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
  it into the agent's output contract. Without a mapper, the final answer must already match that contract.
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

Returns `202` with a feedback id. Processing is asynchronous ([06-memory.md](06-memory.md)). `GET /feedback/{id}` shows
status and per-item outcomes.

## Playground feedback

In the playground, "correct this output" sends the corrected output through the same pipeline, with the playground
scope and an implicit policy built from the agent's eval scoring config. This lets the whole learning loop be tested
in minutes.
