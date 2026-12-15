# Decision records

One file per decision: context, decision, consequences, and what it replaced. A reversed decision gets a new record
that names the one it supersedes; the old record's status changes to "Superseded by NNNN". Records are never deleted.

| # | Decision | Status |
|---|---|---|
| [0001](0001-generic-platform-first.md) | Phase 1 is the generic platform; ER appeal is the reference application | Accepted |
| [0002](0002-langgraph-engine.md) | LangGraph is the fixed agent engine | Accepted |
| [0003](0003-model-access-litellm.md) | All models through `langchain-litellm` and the LiteLLM proxy, in every environment | Accepted |
| [0004](0004-postgres-single-store.md) | Postgres in Docker is the single store; Alembic migrations | Accepted |
| [0005](0005-agents-as-data-tools-as-code.md) | Agents and skills are data in Postgres; tools are code | Accepted |
| [0006](0006-linear-steps.md) | Agents are linear steps: tool steps and agent steps, with `for_each` | Accepted |
| [0007](0007-memory-scopes.md) | Memory belongs to a playground or application scope and never flows between them | Accepted |
| [0008](0008-delayed-feedback.md) | Feedback is a final answer from the consuming system, diffed asynchronously | Accepted |
| [0009](0009-evals-and-publish-gate.md) | Evals are built in, share the comparison engine, and gate publishing | Accepted |
| [0010](0010-worker-and-job-queue.md) | A separate worker with a Postgres job queue runs all background work | Accepted |
| [0011](0011-react-flow-builder.md) | The agent builder is React Flow over the agent definition | Accepted |
| [0012](0012-monorepo-layout.md) | One repo, separately built packages | Accepted |
| [0013](0013-deferred-from-spec-v2.md) | What SPEC_v2 had that phase 1 defers or drops | Accepted; its flows row superseded by [0016](0016-application-workflows.md) |
| [0014](0014-ui-direction.md) | The UI follows the agent-platform demo, mapped onto the phase 1 model | Accepted; shell and layouts superseded by [0018](0018-ui-workspace.md) |
| [0015](0015-small-files-and-tailwind.md) | Files stay under 100 lines of code, grouped by area; the UI uses Tailwind | Accepted |
| [0016](0016-application-workflows.md) | Applications are built like agents: a versioned workflow of agent and tool steps, linear or parallel | Accepted |
| [0017](0017-images-to-the-model.md) | Agent steps show images in their inputs to the model: blob references with an image type, sent as `image_url` parts through the proxy | Accepted |
| [0018](0018-ui-workspace.md) | One workspace: a left menu, full-height object pages shared by agents and applications, light canvases, a split run inspector | Accepted |
| [0019](0019-reasoning-and-streaming.md) | Agent steps can reason through a model setting; reasoning is kept on `model_call` events; model output streams as unstored deltas the inspector and consuming systems may read | Accepted |
| [0020](0020-memory-tools.md) | Agent steps can search memory (`recall_memory`) and write lessons (`remember`) during a task; writes are deduplicated, count distinct cases, and start as candidates | Accepted |
