# agent-platform

A generic, config-driven agent platform. The spec in [docs/](docs/README.md) is the source of truth; read
[docs/README.md](docs/README.md) first, then [docs/roadmap.md](docs/roadmap.md) for where the build stands.

## How we work

- **Spec, then plan, then code.** Change the spec first, agree a plan, and only then write code. Ask before starting
  code for a new slice. Change the spec in the same pull request as the code it describes.
- **Slices in order.** A slice starts only when the previous one's "done when" check passes. Its status in
  [docs/roadmap.md](docs/roadmap.md) is updated in the change that completes it.
- **Open questions carry a default** ([docs/open-questions.md](docs/open-questions.md)): build with the default,
  never block on the question.

## Rules that are not negotiable

- **Models only through the company LiteLLM proxy**, with Okta client credentials. Never add a provider SDK. Model
  ids are opaque, taken as they are from the proxy's `GET /v1/models`. `LLM_MODE=fake` runs offline.
- **Generic core, domain at the edge.** Nothing ER, medical or appeal-specific goes in `packages/core` or
  `services/`. Domain knowledge lives in tools, skills, contracts and application config.
- **At most 100 lines of code per file**, grouped by area, one thing per file, no `utils` modules. Exceptions only in
  `.file-size-allow` with a reason. Rules: [docs/13-code-conventions.md](docs/13-code-conventions.md).
- **UI:** React + Tailwind (theme tokens, no per-component CSS) + React Flow.
- **Storage:** Postgres (with pgvector) in Docker for development.

## Commands

`make setup`, `make db-up`, `make migrate`, `make dev`, `make lint`, `make test`, `make tools-lock`.
A change is done when `make lint && make test` pass.
