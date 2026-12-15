# 1. Overview

## Goal

Build a generic, config-driven agent platform. Engineers add tools as Python functions; anyone with access builds
agents in the UI from those tools, versioned skills and contracts; agents are tested in a playground and against
eval sets, published as immutable versions, and used by applications that feed results back so the agents improve.

Phase 1 **is** the platform. The first application on it, ER appeal review (see `archive/`), is the reference
application: it is what we build and measure the platform against, not what the platform is shaped around.

## In scope for phase 1

- Tool registry: Python tools with typed contracts, versions, sync to Postgres, catalog and "try it".
- Skills: versioned markdown, edited and diffed in the UI.
- Agents: definitions stored in Postgres; linear steps (tool steps, agent steps, `for_each`); draft → eval → publish.
- Runtime: LangGraph graph built from the agent version; models through `langchain-litellm`; background worker;
  images in agent step inputs shown to the model.
- Observability: an event per step, model call, tool call and memory read; live streaming; run inspector.
- Memory: playground and application scopes; episodes, corrections, lessons, facts; delayed feedback; agents that
  search memory and write lessons during a task.
- Evaluation: eval sets fed at any time, built-in and tool scorers, version comparison, publish gate.
- Applications: built like agents, as a workflow of agent steps (each pinning an agent version) and tool steps,
  linear or parallel; draft → publish; their own memory per agent, feedback policies, a feedback API.
- UI: one workspace with a left menu: Agents (builder with React Flow, skill editor, contract editor, playground,
  memory, evals, versions), Tools catalog, Applications (with a workflow builder on the same canvas), Runs.

## Not in phase 1

Recorded in [decisions/0013](decisions/0013-deferred-from-spec-v2.md) with the reason for each:

- Conditional branches, in agents or workflows. (Workflows have parallel steps; every step still runs.)
- Parallel steps inside an agent's step list (agents stay linear; [0006](decisions/0006-linear-steps.md)).
- Embeddings and vector recall (pgvector is installed but unused).
- Reflection model call after runs.
- App-shared memory and promotion across applications.
- A2A serving, AgentCore deployment, overlays.
- Multi-tenancy and roles. An auth module: authentication is Okta, done by the UI and by the auth layer in front of the API.
- Real PHI. Development uses synthetic data only.

## Users

| User | Uses | Does |
|---|---|---|
| Platform engineer | Code, Tools catalog, Runs | Writes and versions tools, runs the platform |
| Agent builder | Agents | Builds agents, edits skills, tests in the playground, runs evals, publishes |
| Senior reviewer | Agents and Applications (Memory, Evals) | Approves lessons, reviews corrections, signs off skill changes |
| Consuming system | API | Runs published agents, sends feedback later |

## How we know phase 1 worked

1. **Generic:** a second agent of a different shape (for example a page reader with `for_each`, then a coder-style
   single agent step) is built entirely in the UI from registered tools, with no change to core code.
2. **Observable:** any run can be replayed from its events in the run inspector, including each model call's context
   and each memory item read and whether it was used.
3. **Improves:** on the same held-out eval set, an agent with application memory built from feedback scores higher, or
   uses fewer tool calls or tokens, than with memory off.
4. **Safe to change:** a skill change that lowers the eval score cannot be published; applications keep running their
   pinned version until they choose to upgrade.
5. **Isolated:** playground memory never appears in an application run, and two applications using the same agent
   never see each other's memory.
