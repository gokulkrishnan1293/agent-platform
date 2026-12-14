# 0010 Worker and Postgres job queue

Status: Accepted · 2026-12-14

## Decision
The API never runs agents. A separate worker process claims jobs (`run`, `feedback`, `eval`, `promotion`,
`maintenance`) from a Postgres `jobs` table with `FOR UPDATE SKIP LOCKED` and leases. Run jobs resume from LangGraph
checkpoints on retry. SSE uses `LISTEN/NOTIFY` to wake readers.

## Replaces
SPEC_v2's API background thread calling the agent over A2A.
