# 0006 Agents are linear steps

Status: Accepted · 2026-12-14

## Decision
An agent is an ordered list of steps. A tool step always calls one tool. An agent step runs a model with a skill and
allowed tools in a loop until it calls `submit_output`. Any step can have `for_each` to run once per list element in
parallel. The runtime adds locked steps `load_memory`, `validate_output`, `write_episode`. No branches in phase 1.

## Consequences
- What must always happen is a step, not something the model may skip.
- Loops exist only inside agent steps (tool calls) and via `for_each`.
- Branches can be added later as a new step type without changing existing definitions.

## Replaces
SPEC_v2's split into "generic agents" and "pipeline agents": both are now the same definition with different steps.
