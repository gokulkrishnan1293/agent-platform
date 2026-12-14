# 0016 Applications are built like agents: a versioned workflow of agent and tool steps

Status: Accepted · 2026-12-14

## Context
Phase 1 applications pinned agents and ran them one at a time; composing them was phase 2 (0013). The reference
application is naturally several agents on one record: a reader, then diagnosis, service and MAR agents that do not
depend on each other. Without workflows the consuming system would have to orchestrate them itself, and the
platform could not show or replay a case end to end.

## Decision
- An application is built like an agent: a definition with contracts and steps, a draft edited in the same builder,
  and immutable published versions. One version is live; runs use it. Publishing is ungated for now.
- Every application is a workflow; one that runs a single agent is a one-step workflow. An agent step pins an agent
  version (`agent: {name, version}`, like a tool step's tool) and carries that agent's memory mode and feedback
  policy, and runs it as a child run. There is no separate list of linked agents to keep in step with the workflow.
- Order comes from `after`: omitted means the previous step (linear), several steps mean a join, and independent
  steps run in parallel. Steps may only wait for earlier steps, so there are no cycles. No conditional branches.
- A child run is an ordinary agent run. Memory scopes, episodes, feedback and the feedback API stay per agent;
  each agent is used by at most one step. The platform keeps its own per-agent record (`application_agents`),
  written from the live version, for memory scopes and feedback.
- The workflow builder and the run inspector reuse the agent builder's React Flow canvas.

## Consequences
- Re-pinning an agent becomes a published application change, with history and rollback, instead of an instant edit.
- Consuming systems call the application, not one of its agents: `POST /applications/{app}/runs` takes the
  workflow's input. Running one agent directly is a one-step application.
- Memory still never crosses agents (0007): a workflow passes outputs between steps, not memory.
- Agents keep linear steps (0006). Parallel steps exist only in workflows.
- The run model gains workflow runs and child runs; the worker runs child runs inside the workflow run's job.

## Replaces
- 0013, row "Flows, Reconcile, merge node, Application Studio pipeline": was phase 2. Reconcile and merge are tool
  steps; there is no dedicated merge node.
- 0001: "the appeal pipeline's multi-agent flow waits for flows in phase 2".
- 0011: "a free-form flow canvas for composing agents is phase 2". The canvas is not free-form: it draws `after`.
- 0014, row "Application pipeline with parallel agents and Reconcile": was phase 2 with independent agent cards.
