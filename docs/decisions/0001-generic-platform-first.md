# 0001 Phase 1 is the generic platform

Status: Accepted · 2026-12-14

## Context
The inputs (`archive/SPEC_v2.md`, the CLAIRE console, the phase 1 and phase 2 appeal-review plans) mix a medical coding
application with the platform that runs it. The phase 2 plan put the platform after a hand-built appeal pipeline.

## Decision
Phase 1 builds the generic, config-driven agent platform. ER appeal review is the reference application used to prove
it. Core code knows nothing domain-specific; page taxonomy, evidence rules, code sets, rule packs and verdicts live in
tools, skills, contracts and application config.

## Consequences
- Success is measured by building several differently shaped agents with no core change (01-overview).
- Domain tools live in `packages/tools` areas, not in `core`.
- The appeal pipeline's multi-agent flow (merge, reviewer) waits for flows in phase 2.

## Replaces
The phase 2 plan's order "finish the appeal pipeline end to end, then generalise".
