# 0009 Evals gate publishing

Status: Accepted · 2026-12-14

## Decision
Eval sets belong to agents and accept cases at any time (manual, JSONL, from playground runs, from reviewed application
runs). Scoring uses the same comparison engine as feedback. Publishing requires an eval run of the exact draft
(`definition_hash`) that meets the agent's `eval_gate`, or an explicit "publish ungated" confirmation that is recorded.

## Consequences
- "What counts as right" is defined once per collection and reused.
- Memory improvement is measured as memory `frozen` vs `off` on the same set.
