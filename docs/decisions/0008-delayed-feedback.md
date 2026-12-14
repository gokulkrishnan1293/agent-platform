# 0008 Delayed feedback

Status: Accepted · 2026-12-14

## Context
Agents mostly run as pipeline jobs. The consuming application does its own handling; a person reviews later, from a day
to weeks after the run. Applications differ in what they send.

## Decision
Feedback is the final answer for a case, sent by the consuming system to the feedback API at any time, in any number of
revisions. A feedback job maps it (optional mapper tool), diffs it per item collection with the comparison engine,
writes corrections, credits or blames the memory used per item, and marks the episode reviewed. Each application has a
feedback policy (key, window, mapper, match and compare fields, producer steps).

## Consequences
- Run-time memory writes only what is known then (episode, output, `memory_used` per item).
- Output items carry stable ids and lineage.
- Feedback processing is idempotent and counts distinct cases.

## Replaces
SPEC_v2's per-finding accept/reject/correct in our own UI as the only feedback path.
