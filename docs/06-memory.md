# 6. Memory

Agents are task agents, not chat agents. Memory is not conversation history: it is **what the agent learned from
doing the task** — how earlier tasks went, what reviewers corrected, and the lessons and facts that follow.
Contract: [contracts/memory-item.schema.json](contracts/memory-item.schema.json).

## Scopes

| Scope | Written by | Read by |
|---|---|---|
| `playground/<agent>` | Playground runs of that agent, and feedback given in the playground | Playground runs of that agent |
| `app/<application>/agent/<agent>` | That agent's runs in that application, and that application's feedback | That agent's runs in that application |

- Scopes never share items. An agent's first live version in an application starts that application's memory **empty**; nothing is
  copied from the playground.
- Playground memory is shared by everyone testing the agent, can be reset, and spans agent versions. A reset deletes
  the scope's memory items; runs, feedback and their outcomes stay.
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
- `review_status: awaiting_feedback`, and `review_due_at` from the application's feedback window (`window_days`,
  30 days without a policy and in the playground).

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

### Comparison settings: agent default, application override

How items are paired and compared is set at two levels, per item collection:

1. **Agent level (default).** The output schema's `x-item-collections` entry may carry `match` (fields that pair an
   item with its counterpart) and `compare` (fields whose difference counts, with a comparator), the same shape as an
   eval set's `scoring.collections`. If `match` is absent the collection's `label` field is used; if `compare` is absent
   every other field of the item is compared `normalised`. Playground feedback always uses this level.
2. **Application level (override).** An application's feedback policy (`collections`) replaces the agent level for
   that collection only, field lists included. Collections the policy does not name keep the agent level.

The fields `item_id` and `memory_used` are never compared.

### Playground feedback

**Correct output** on a playground run sends `POST /runs/{id}/feedback` with the corrected output in the agent's
output contract (no mapper). It goes through the same feedback job as application feedback, with these differences:

- **Case key.** A playground run's `case_key` is `sha256:` + the hash of its canonical input JSON (sorted keys, no
  whitespace), unless the user typed one in the playground side panel. Re-running the same input is the same case.
- **Scope.** Corrections land in `playground/<agent>`; the run is named directly, so step 1 does not search by key.
- **Revision.** Each correction of the same run gets the next revision; the latest replaces the earlier effects.
- **Partial.** Off: the corrected output is the whole answer, so removed items are `extra` and added ones `missed`.
- Eval and `tool_test` runs cannot receive feedback.

Rules that make delayed feedback safe:

| Situation | Rule |
|---|---|
| Feedback sent twice or edited | Idempotent: keyed by `(run_id, revision)`. A higher revision replaces the earlier one's effects: outcomes are recomputed and counters adjusted. |
| Only some items reviewed | The policy can mark feedback `partial`; then only items present in the final answer count, and nothing is `missed`. |
| No feedback by `review_due_at` | A maintenance job marks the episode `unreviewed`. It still serves as a precedent; it never counts as confirmation. Feedback that arrives later still applies and marks it `reviewed`. |
| Same case run many times | Promotion counts distinct `case_key`s, not runs. |
| Agent version changed meanwhile | Corrections carry the agent and skill version that made the mistake. A reviewer (or the eval that showed the fix) can mark them `addressed` by a newer version. |
| Reviewers disagree | Both outcomes are kept, counted per case; a later revision from the consuming system wins for that case. |
| Missed items have no producer | The policy maps each collection to the step that produces it; missed items are charged to that step. |

### Promotion (job, code only in phase 1)

- Corrections are grouped by **signature**: collection, outcome, the sorted changed fields, and the item's
  match-field values folded like the `normalised` comparator. Finer grouping (e.g. code family) is a later
  extension point, not core.
- When a signature reaches `promote_after` distinct `case_key`s (default 3) in one scope, the job creates one
  **candidate lesson** with a templated text and the corrections as provenance. Templates, by outcome:
  - `corrected`: "For {collection} with {match}={value}: reviewers changed {field} from {agent value} to
    {final value} in {n} cases." (the most common change per field across the group)
  - `extra`: "For {collection}, {match}={value} was returned but removed by reviewers in {n} cases."
  - `missed`: "For {collection}, {match}={value} was missing and added by reviewers in {n} cases."
- A signature promotes once. Later corrections with that signature are added to the existing lesson's provenance and
  its case count, whatever its status. Facts are written by hand only in phase 1.
- Candidates become `active` either automatically (`auto_activate: true`) or when a reviewer approves them in the UI.
  Reviewers can also edit the text, or write lessons and facts by hand.
- A lesson whose `hurt` exceeds `helped` by 2 or more (`memory.demote_margin`) goes back to `candidate` and is flagged
  for review.
- A reflection model call that proposes lessons from episodes is planned, off by default
  ([open-questions.md](open-questions.md)).

## Reading memory (`load_memory`)

1. **Scope:** the run's scope only. In memory mode `frozen`, only the items in the eval run's snapshot.
2. **Filter:** kinds `lesson` and `fact` with `status = active`, plus corrections not `addressed` for this version;
   task keys from the memory policy match the item's keys; not expired. **Episodes are never loaded into the prompt
   in phase 1**: they are stored, shown in the Memory tab and run inspector, and carry review outcomes. Precedent
   summaries built from episodes come with reflection ([open-questions.md](open-questions.md)).
3. **Search:** Postgres full-text search (`simple` configuration, so codes stay whole) of the item text against the
   search terms from the input (`memory.search_from`). With no search terms, every filtered item qualifies.
   Embeddings come later as an extra signal, not a replacement.
4. **Rank and cap:** by text rank, then `helped − hurt`, then most recent; at most `memory.max_items` (default 8).
   Lessons and facts are taken before corrections.
5. **Deliver:** to agent steps with `receive_memory: true` (default: all agent steps), as a "What you've learned"
   section after the skill, listing each item's id and text. Each item's `uses` grows by one per run that loads it.
6. **Cite:** when memory was delivered, the step's `submit_output` schema gains an optional `memory_used: [id]` on each
   item of the item collections it produces. `validate_output` moves those ids into `run_items.memory_used`, drops ids
   that were not loaded for the run (logged as a warning), and strips the field before checking `output_schema`.
7. **Log:** a `memory_read` event lists every item loaded with its rank; the run inspector shows which were then used.

A `recall_memory` tool that lets the model search the same scope mid-run is deferred (not in phase 1).

### Frozen snapshots

An eval run with memory `frozen` stores in `eval_runs.memory_snapshot` the ids and text of every item `load_memory`
could return from the chosen scope at its start (playground scope in slice 6). Every case run reads from that list,
with the text as it was. Items changed or added later do not affect the eval run.

## Identifier check

Every memory text written by code (episodes, corrections, candidates) and every hand-written lesson or fact passes a
check before it is saved. The core check is pattern-based: emails, phone numbers, national-id-like digit groups, dates
of birth (a date next to "DOB" or "born"), and runs of 9 or more digits. An application can add patterns through
config. A failed check drops the text (the item is saved with an empty text and not loaded) and logs the reason;
hand-written items are rejected with `422 identifier_found`. Correction bodies keep only the item's `match` and
changed fields, never whole items or free text from the record.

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
  demote_margin: 2
  auto_activate: false
```

Defaults for an extraction agent: episodes on, reflection off, corrections on, promotion to candidate after 3 distinct
cases, a reviewer activates. Memory then fills itself from runs and feedback without anyone writing lessons by hand.

## Storage

One `memories` table for all scopes and kinds, with a generated `tsvector` column for full-text search and an
`embedding vector` column added later by migration. See [11-data-model.md](11-data-model.md).
