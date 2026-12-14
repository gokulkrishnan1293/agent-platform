# 6. Memory

Agents are task agents, not chat agents. Memory is not conversation history: it is **what the agent learned from
doing the task** — how earlier tasks went, what reviewers corrected, and the lessons and facts that follow.
Contract: [contracts/memory-item.schema.json](contracts/memory-item.schema.json).

## Scopes

| Scope | Written by | Read by |
|---|---|---|
| `playground/<agent>` | Playground runs of that agent, and feedback given in the playground | Playground runs of that agent |
| `app/<application>/agent/<agent>` | That agent's runs in that application, and that application's feedback | That agent's runs in that application |

- Scopes never share items. Linking an agent to an application starts that application's memory **empty**; nothing is
  copied from the playground.
- Playground memory is shared by everyone testing the agent, can be reset, and spans agent versions.
- Every item is tagged with the agent version and skill version it came from.
- A lesson that holds everywhere does not travel through memory: someone changes the skill and publishes a new agent
  version; applications get it when they upgrade.

### Memory mode per run

| Mode | Reads | Writes | Used by |
|---|---|---|---|
| `on` | yes | yes | Playground (default), application runs |
| `frozen` | a snapshot taken at the start of an eval run | no | Evals measuring "memory on" |
| `off` | no | no | Evals (default), clean playground tests |

## The run log is not memory

Every run keeps its full history in `run_events` ([08-runs-and-events.md](08-runs-and-events.md)). Memory items point to
runs by id; they never copy the log.

## Kinds of memory item

| Kind | What it says | Written | Shown to the model as |
|---|---|---|---|
| `episode` | What kind of task this was and how the agent worked it: task keys, steps and tools used, which fetched pages were cited, retries and whether they helped, validation result, tokens, and later the review outcome | By code, at the end of every run (`write_episode`) | A precedent on similar tasks: "on 3 similar tasks, pages typed X held the evidence" |
| `correction` | What the agent returned for an item, what the final answer was, which fields changed | By the feedback job | "Earlier you returned X for a similar case; the reviewed answer was Y" |
| `lesson` | How to work | Promoted from repeated corrections or episodes, or written by a reviewer | "What you've learned" |
| `fact` | Something true about the domain or a source | Promoted from repeated corrections, or written by a reviewer | "What you've learned" |

No item holds patient identifiers or record text. Episodes keep structure (page types, counts, codes, outcome). Every
candidate passes an identifier check before it is saved; a failed check drops the text and logs the reason.

Each item has a `status`:

- `candidate`: proposed, not yet shown to the model (lessons and facts only)
- `active`: shown to the model
- `addressed`: a newer skill version fixes what this correction was about; kept as history, not loaded for that
  version or later
- `retired`: turned off by a person
- `expired`: past `expires_at`

## Writing memory: two stages

Feedback arrives hours to weeks after a run. So memory is written in two stages: what is known at run time, and what is
known once the final answer arrives.

```
Run time                                  Later (when feedback arrives)
────────                                  ─────────────────────────────
run → output (immutable, per-item ids)    POST /feedback {key, final_answer, revision}
    → memory_used per item                      │ enqueue feedback job
    → episode, review_status: awaiting          ▼
                                          feedback job (worker)
                                            1. find the run(s) by key
                                            2. map final answer → agent output contract (mapper tool, optional)
                                            3. diff per item collection (comparison engine)
                                            4. store per-item outcomes
                                            5. write corrections for corrected / extra / missed items
                                            6. credit or blame the memory used for each item
                                            7. episode → reviewed
                                            8. enqueue promotion check
```

### Stage 1: at run time (`write_episode`)

Python builds the episode from the run's events; no model call. It records:

- task keys from the memory policy (e.g. `document_type`, `source`, `payer`),
- steps and tools used, tool-call counts, pages or objects fetched and which of them ended up cited in the output,
- retries and whether they changed the result,
- output validation result, tokens, duration,
- `memory_used` per output item,
- `review_status: awaiting_feedback`, and `review_due_at` from the application's feedback window.

### Stage 2: the feedback job

Feedback is the **final answer from the consuming system**, sent whenever it is ready. How it is keyed, mapped and
compared is the application's feedback policy ([09-applications.md](09-applications.md)). The job:

1. **Finds the run.** By `(application, key)`; the latest succeeded run for that key unless the request names a `run_id`.
2. **Maps.** If the policy names a mapper tool, the final answer is translated into the agent's output contract.
3. **Diffs.** The comparison engine pairs items per collection using the policy's `match` fields and compares the
   `compare` fields. Each agent item gets one outcome: `confirmed`, `corrected` or `extra`; each unmatched final item
   is `missed`.
4. **Stores outcomes** in `feedback_items`, one row per item, with the changed fields.
5. **Writes corrections** for `corrected`, `extra` and `missed` items, in the scope of the run.
6. **Credits memory.** For each item, the memory items in its `memory_used` get `helped += 1` if the outcome is
   `confirmed`, `hurt += 1` otherwise. Memory not used for that item is untouched.
7. **Marks the episode reviewed** with outcome counts.
8. **Enqueues a promotion check** for the scope.

Rules that make delayed feedback safe:

| Situation | Rule |
|---|---|
| Feedback sent twice or edited | Idempotent: keyed by `(run_id, revision)`. A higher revision replaces the earlier one's effects: outcomes are recomputed and counters adjusted. |
| Only some items reviewed | The policy can mark feedback `partial`; then only items present in the final answer count, and nothing is `missed`. |
| No feedback by `review_due_at` | A maintenance job marks the episode `unreviewed`. It still serves as a precedent; it never counts as confirmation. |
| Same case run many times | Promotion counts distinct `case_key`s, not runs. |
| Agent version changed meanwhile | Corrections carry the agent and skill version that made the mistake. A reviewer (or the eval that showed the fix) can mark them `addressed` by a newer version. |
| Reviewers disagree | Both outcomes are kept, counted per case; a later revision from the consuming system wins for that case. |
| Missed items have no producer | The policy maps each collection to the step that produces it; missed items are charged to that step. |

### Promotion (job, code only in phase 1)

- Corrections are grouped by **signature**: collection, outcome, the changed fields, and the item's match-field values
  normalised (e.g. code family).
- When a signature reaches `promote_after` distinct cases (default 3) in one scope, the job creates a **candidate
  lesson or fact** with a templated text and the corrections as provenance.
- Candidates become `active` either automatically (`auto_activate: true`) or when a reviewer approves them in the UI.
  Reviewers can also edit the text, or write lessons and facts by hand.
- A lesson whose `hurt` exceeds `helped` by a set margin goes back to `candidate` and is flagged for review.
- A reflection model call that proposes lessons from episodes is planned, off by default
  ([open-questions.md](open-questions.md)).

## Reading memory (`load_memory`)

1. **Scope:** the run's scope only.
2. **Filter:** `status = active` (plus all corrections not `addressed` for this version); task keys from the memory
   policy match the item's keys; not expired.
3. **Search:** Postgres full-text search of the item text against search terms from the input
   (`memory.search_from` in the policy). Embeddings come later as an extra signal, not a replacement.
4. **Rank and cap:** by text rank, `confidence`, and `helped − hurt`; at most `memory.max_items` (default 8) per step.
5. **Deliver:** to agent steps with `receive_memory: true` (default: all agent steps), as a "What you've learned"
   section listing each item's id and text. The model reports which ids it relied on per item (`memory_used`).
6. **Log:** a `memory_read` event lists every item loaded with its rank; the run inspector shows which were then used.

A `recall_memory` tool lets the model search the same scope mid-run; it is off unless the step lists it.

## Memory policy (per agent version)

```yaml
memory:
  keys:                      # task keys stored on episodes and used to filter recall
    document_type: $input.document_type
    source: $input.source
  search_from: [$input.billed_codes]
  max_items: 8
  write_episodes: true
  promote_after: 3
  auto_activate: false
```

Defaults for an extraction agent: episodes on, reflection off, corrections on, promotion to candidate after 3 distinct
cases, a reviewer activates. Memory then fills itself from runs and feedback without anyone writing lessons by hand.

## Storage

One `memories` table for all scopes and kinds, with a generated `tsvector` column for full-text search and an
`embedding vector` column added later by migration. See [11-data-model.md](11-data-model.md).
