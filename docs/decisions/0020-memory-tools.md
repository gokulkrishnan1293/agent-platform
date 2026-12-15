# 0020 Agent steps can search memory and write lessons during a task

Status: Accepted · 2026-12-15

## Context
Memory fills only from feedback. A run with no feedback adds an episode, which records counts of steps and tool calls,
and episodes are never shown to the model. So in the playground, or in an application whose consuming system is slow
to send final answers, nothing a run works out is available to the next run.

`load_memory` searches once, before the first step, with terms taken from the run's input. Anything the agent
discovers while it works (a code on page 7, an unusual source, two sources that disagree) can't trigger a search.

Whether `load_memory` should also change (what is preloaded, and how it is ranked) is still open and is not part of
this decision.

## Decision
- **Two memory tools.** When an agent version's memory policy turns them on, the runtime offers agent steps that
  receive memory two tools besides their own: `recall_memory`, to search the run's scope mid-task, and `remember`, to
  write a lesson or fact. Like `submit_output`, they are runtime tools: not in the registry or the Tools catalog,
  not versioned, and generic. `load_memory` is unchanged.
- **The agent can only add.** `remember` saves a new item or adds support to an existing one, and may propose a new
  wording. It never edits, retires or deletes. The platform, not the model, sets the scope, task keys, versions, run
  and case.
- **No repeats.** Before saving, `remember` looks for the same lesson in the scope: the same text once normalised, the
  item the model names with `same_as`, or a similar text by Postgres trigram similarity (`pg_trgm`). A match adds
  support instead of a new item. Support counts distinct cases, never runs. A run can't support an item it was given,
  so a lesson can't confirm itself.
- **Trust.** What the agent writes is saved as a `candidate`. It becomes `active` when a reviewer approves it, or on
  its own once `activate_after` distinct cases (default 3) support it. `recall_memory` returns only `active` items,
  unless the policy sets `recall_tool.include_candidates`. Then candidates are returned too, labelled unverified with
  their case count; runs given a candidate then can't support it, so it mostly activates through a reviewer. Feedback
  credits and demotes these items like any other, and a demoted item is reactivated only by a reviewer.
- **Off by default.** Both tools are opted into per agent version, so versions published earlier behave as they did.
- **Never in evals.** Memory `off` offers neither tool. Memory `frozen` offers `recall_memory` over the eval run's
  snapshot, and never `remember`.

## Consequences
- The memory-policy contract gains `recall_tool` and `remember_tool`. The memory-item contract gains
  `written_by: agent` and a lesson body with the producing step and proposed wordings. Events gain a `memory_write`
  shape and a query on `memory_read`.
- Migration `0009_memory_tools` adds `pg_trgm`, `memories.text_hash` and a trigram index.
- Agent-written text has no ground truth behind it. Its protections are the identifier check, the instruction to state
  general rules, distinct-case support with no self-support, review, and demotion by feedback. The identifier check is
  pattern-based and won't catch names, so `activate_after: 0` (review only) is available to applications that need it.
- Each tool call is one more model turn. Per-step caps (`max_calls`, `max_writes`) bound the cost.
- A reflection job after runs, reflection notes on episodes, precedents from episodes, and changes to preloading stay
  open ([open questions 3 and 23](../open-questions.md)).

## Replaces
"A `recall_memory` tool that lets the model search the same scope mid-run is deferred" in 06-memory, and lessons and
facts coming only from promotion or a person.
