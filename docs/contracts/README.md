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
| [application-definition.schema.json](application-definition.schema.json) | An application draft or version: linked agents and workflow | [application-appeal.json](examples/application-appeal.json) |
| [run.schema.json](run.schema.json) | A run: agent, workflow or `tool_test` | [run.json](examples/run.json), [run-workflow.json](examples/run-workflow.json) |
| [run-event.schema.json](run-event.schema.json) | One event | [run-event-model-call.json](examples/run-event-model-call.json) |
| [memory-item.schema.json](memory-item.schema.json) | A memory item | [memory-correction.json](examples/memory-correction.json), [memory-episode.json](examples/memory-episode.json) |
| [feedback.schema.json](feedback.schema.json) | Feedback request and feedback policy | [feedback-request.json](examples/feedback-request.json), [feedback-policy.json](examples/feedback-policy.json), [feedback-item-outcome.json](examples/feedback-item-outcome.json) |
| [eval-case.schema.json](eval-case.schema.json) | Eval case and eval scoring config | [eval-case.json](examples/eval-case.json), [eval-scoring.json](examples/eval-scoring.json) |

Conventions: field names are `snake_case`; ids are `<prefix>_<ulid>` (prefixes in
[11-data-model.md](../11-data-model.md#ids)); schema-extension keys start with `x-`.
Changing a schema incompatibly needs a decision record and a migration.

**A model accepts exactly what its schema accepts.** Where a schema sets `additionalProperties: false` (or
`unevaluatedProperties: false`), the model forbids extra fields; where it doesn't, the model keeps them. Where a schema
picks a sub-shape by a sibling field (`run-event.data` by `kind`, `memory-item.body` by `kind`), the model checks the
same sub-shape. When a schema changes, its model changes in the same commit, and the tests prove they agree:

- every example validates against its schema and round-trips unchanged through its model
  (`model_dump(mode="json", exclude_unset=True)`);
- a set of invalid variants is rejected by both;
- every file in `examples/` is listed in the test manifest, so a new example can't go untested.

Examples that are `$defs` of a schema (feedback, eval) are tested against that `$def`.
