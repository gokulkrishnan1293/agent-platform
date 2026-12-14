# 0007 Memory scopes

Status: Accepted · 2026-12-14

## Decision
Memory belongs to exactly one scope: `playground/<agent>` (shared by everyone testing that agent) or
`app/<application>/agent/<agent>`. Items never move between scopes. Linking an agent to an application starts empty.
Lessons that hold everywhere travel as skill changes in a new agent version. Memory items are episodes, corrections,
lessons and facts; the run log is not memory.

## Consequences
- Agent builders can watch memory form in the playground before any application exists.
- Evals run with memory `off` or `frozen`, never writing.

## Replaces
SPEC_v2 §9 "agents are stateless in Agent Studio" (playground runs now build playground memory), and app-shared memory
with promotion (deferred).
