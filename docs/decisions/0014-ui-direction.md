# 0014 UI direction from the agent-platform demo

Status: Accepted · 2026-12-14 · Shell and screen layouts superseded by [0018](0018-ui-workspace.md); the visual language stands

## Context
The agent-platform demo (`archive/agent-platform-demo.html`) is a clickable React mock of Agent Studio and
Application Studio, built on sample data. It shows several things phase 1 does not have: A2A runtimes, graph
overlays, multi-agent pipelines and cross-application promotion. Its layout and visual language are a better fit
than the CLAIRE console's.

## Decision
[10-ui.md](../10-ui.md) takes the demo's shell, visual language and screen layouts, and maps each screen onto the
phase 1 model:

| Demo | Phase 1 |
|---|---|
| Agent Studio / Application Studio switch; Agents · Tools segment | Taken as is |
| Instrument Serif + Inter + JetBrains Mono, paper background, teal-green accent, event-kind colours | Taken; default for open question #9 |
| Agent cards: eval ring vs gate, "found · 30 days", runs/tokens/cost, running border, "to review" | Taken. "Found" is the count of items in the first item collection; cost only when the proxy reports it |
| Agent drawer tabs | Taken: Overview, Steps, Contract, Memory, Review, Evals, Versions, Call it |
| "Run" tab with an AgentCore `curl` | Becomes **Call it**: our `POST /applications/{app}/runs` |
| "Train" tab: promote a lesson across applications as lesson, skill or graph step | Becomes **Review**: approve or retire candidates within the scope, or copy a lesson into a skill draft. Cross-application checks stay deferred (0007, 0013) |
| Graph canvas with branches, visit %, overlay toggle | Builder canvas over linear steps (0006, 0011) with per-step run counts. No branches, no overlays |
| Playground session with inputs from the contract, inline trace, "Save as eval case" | Taken. Follow-up "why" chat is not: the inspector's decision summaries answer it |
| Tools table with MCP Gateway / Python source, degraded status | Taken without "source": every tool is Python (a tool may call a gateway internally). Degraded is computed from the error rate |
| Register-agent wizard (ARN, agent card) | Its stepper layout is reused for **New agent**; registering external runtimes stays dropped |
| Application pipeline with parallel agents and Reconcile | Phase 2. Phase 1 shows linked agents as independent cards with pinned versions and upgrade badges |
| Application KPIs, memory on vs off, blame by agent | KPIs and memory on vs off taken. Blame by agent becomes **where corrections land, by step** |
| Run view: agent orbs, per-agent canvas, full-flow swimlanes, movie | Inspector views **Steps**, **Timeline** (lanes per step) and **Replay** (the movie layout). Orbs wait for multi-agent flows |
| Step detail panel with "decision summary", memories with match score and used / not used | Taken. Decision summary is a new `model_call` field: the visible text the model returned, never hidden reasoning |

## Consequences
- `model_call` events gain `decision_summary` and `cost_usd`; run `usage` gains `cost_usd`.
- Open question #9 now defaults to the demo's style.
- 0013's "movie view" row changes: the replay uses the movie layout over the event log.

## Replaces
The CLAIRE-console visual default in the first version of 10-ui.md.
