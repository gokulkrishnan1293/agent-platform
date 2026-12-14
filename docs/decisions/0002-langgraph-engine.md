# 0002 LangGraph is the fixed agent engine

Status: Accepted · 2026-12-14

## Decision
Every agent run is a LangGraph graph compiled from the agent definition. Checkpoints use `langgraph-checkpoint-postgres`.
No other agent framework is supported in phase 1.

## Consequences
- The graph builder is the one place that knows how definitions map to LangGraph (`for_each` → `Send`).
- Versions are pinned in `uv.lock`; upgrades are their own change with the eval suite run before merging.
