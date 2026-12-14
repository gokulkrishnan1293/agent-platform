# Contracts

JSON Schema (draft 2020-12) for everything that crosses a boundary: stored definitions, API bodies, events.
`platform_core.definitions` holds the matching pydantic models; a test checks that every example in `examples/`
validates against its schema and round-trips through the model.

| Schema | Describes | Example |
|---|---|---|
| [common.schema.json](common.schema.json) | Shared pieces: ids, versions, references, model settings, limits | — |
| [agent-definition.schema.json](agent-definition.schema.json) | An agent draft or version | [agent-reader.json](examples/agent-reader.json), [agent-diagnosis.json](examples/agent-diagnosis.json) |
| [tool-definition.schema.json](tool-definition.schema.json) | A registered tool, as synced to `tools` | [tool-read-page-map.json](examples/tool-read-page-map.json) |
| [skill-version.schema.json](skill-version.schema.json) | A skill version | [skill-version.json](examples/skill-version.json) |
| [run.schema.json](run.schema.json) | A run | [run.json](examples/run.json) |
| [run-event.schema.json](run-event.schema.json) | One event | [run-event-model-call.json](examples/run-event-model-call.json) |
| [memory-item.schema.json](memory-item.schema.json) | A memory item | [memory-correction.json](examples/memory-correction.json), [memory-episode.json](examples/memory-episode.json) |
| [feedback.schema.json](feedback.schema.json) | Feedback request and feedback policy | [feedback-request.json](examples/feedback-request.json), [feedback-policy.json](examples/feedback-policy.json) |
| [eval-case.schema.json](eval-case.schema.json) | Eval case and eval scoring config | [eval-case.json](examples/eval-case.json) |

Conventions: field names are `snake_case`; ids are `<prefix>_<ulid>`; schema-extension keys start with `x-`.
Changing a schema incompatibly needs a decision record and a migration.
