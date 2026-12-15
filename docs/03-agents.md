# 3. Agents

An agent is data: a row in Postgres, built in the UI, versioned, and turned into a LangGraph graph when it runs.
Contract: [contracts/agent-definition.schema.json](contracts/agent-definition.schema.json).

## What an agent definition holds

| Field | Meaning |
|---|---|
| `name` | Slug, unique (`reader`, `diagnosis`). |
| `version` | Semver. Breaking change to `input_schema` or `output_schema` → major. |
| `description` | One or two sentences; shown on cards and to consuming systems. |
| `input_schema` | JSON Schema for the run input. |
| `output_schema` | JSON Schema for the run output. May declare item collections (below). |
| `model` | Default model settings for agent steps: model id as listed by the LiteLLM proxy (picked from its model list), temperature, max tokens, [reasoning](#reasoning), extra params. |
| `steps` | Ordered list of tool steps and agent steps. |
| `output` | Reference to what becomes the run output. Default: the last step's output. |
| `memory` | Memory policy: keys, how many items to load, which steps receive them, and the memory tools. See [06-memory.md](06-memory.md). |
| `limits` | Run-wide limits: total tokens, wall-clock timeout. |
| `eval_gate` | Which eval set and pass criteria a draft must meet before it can be published. |

## Steps

Steps run in order. Every step has an `id` (slug, unique within the agent), `inputs` (a map of references and
literals), and optionally `for_each`.

### Tool step

Calls one tool, always. No model.

```yaml
- id: split
  type: tool
  tool: { name: split_document, version: "1" }   # major version; resolved to exact at publish
  inputs: { document: $input.document }
```

### Agent step

A model with a skill and a set of allowed tools. The runtime runs a loop:

1. Build the context: platform preamble + skill body + "What you've learned" (memory, if this step receives it) +
   the step inputs as JSON, followed by any [images](#images) in them.
2. Call the model with the allowed tools **plus `submit_output`**, a tool the runtime adds whose arguments are the
   step's output schema, and, when the memory policy turns them on, the memory tools `recall_memory` and `remember`
   ([06-memory.md](06-memory.md#memory-tools-during-a-task)).
3. Run any tool calls, append results, repeat.
4. Stop when the model calls `submit_output` with arguments that validate. If they don't validate, the error goes
   back to the model; after `limits.max_invalid_outputs` (default 2) the step fails.
5. Stop with `limit_exceeded` if `max_turns`, `max_tool_calls` or the token budget runs out.

```yaml
- id: read_pages
  type: agent
  skill: { name: reader.extract, version: 2 }
  tools:
    - { name: rerender_page, version: "1" }
  output_schema: { $ref: page_result }          # inline JSON Schema in the stored row
  model: { temperature: 0 }                     # overrides agent-level defaults
  limits: { max_turns: 4, max_tool_calls: 6 }
  inputs: { page: $item, document_id: $input.document.id }
  for_each: $steps.split.pages
  max_concurrency: 8
```

Using `submit_output` instead of free-text JSON means the loop has one clear end, the output is always validated,
and the same code works for every provider LiteLLM supports.

### Reasoning

An agent step can ask the model to reason before it answers ([decisions/0019](decisions/0019-reasoning-and-streaming.md)),
with `model.reasoning` on the agent or the step:

```yaml
model: { name: claude-sonnet-5-5, max_tokens: 16000, reasoning: { effort: medium } }
model: { reasoning: { budget_tokens: 8000 } }       # an explicit budget wins over effort
```

- `effort` is `low`, `medium` or `high`, and is sent as LiteLLM's `reasoning_effort`. It works on every provider
  that can reason (Claude, GPT reasoning models, Gemini), so use it by default. `budget_tokens` (at least 1,024) is
  sent as `thinking: {type: enabled, budget_tokens}` and is only for providers that take a budget (Claude, Gemini).
  OpenAI has none, and the proxy drops or refuses it. A step's `reasoning` replaces the agent's as a whole.
  `reasoning: null` on a step turns it off.
- **What comes back depends on the provider.** Claude returns summarised reasoning text, which streams. GPT reasoning
  models return reasoning text only when the proxy serves them through OpenAI's Responses API. Through Chat
  Completions they return only the token count. Either way the step works; the inspector says when there was no
  reasoning text. Confirmed against the company proxy by slice 10's proxy check
  ([roadmap](roadmap.md#slice-10-plan)).
- Reasoning tokens count as output tokens: toward `max_tokens`, the step's token budget and the run's usage.
- Each turn's message goes back to the model unchanged, with whatever thinking the library kept. Through the proxy
  route (`litellm_proxy/`) `langchain-litellm` keeps no signed thinking blocks, because it can't tell which provider
  sits behind a gateway. Anthropic expects them back when thinking is combined with tool use, so whether Claude
  reasoning works over several turns depends on the proxy ([open question 24](open-questions.md)). The loop doesn't
  change: the model still ends with `submit_output`.
- Each model call records how many tokens went to reasoning, a summary and the full text
  ([08-runs-and-events.md](08-runs-and-events.md#events)).
- **Checked on save.** `budget_tokens` must be less than `max_tokens` when both are set (error). Some providers refuse
  `temperature` or a forced `tool_choice` with reasoning, so either one set together with `reasoning` is a warning.
  `reasoning_effort` or `thinking` in `params` is an error: use `reasoning`. Versions published before this rule keep
  working as they are.
- **Model support.** The proxy's model list doesn't say which models can reason. A model that can't fails the call
  with the proxy's message ([open question 21](open-questions.md)).

### Images

An agent step can show images to the model ([decisions/0017](decisions/0017-images-to-the-model.md)). An image is a
blob reference (`blob_id`, `sha256`, `mime`) whose `mime` is `image/png`, `image/jpeg`, `image/webp` or
`image/gif`. Nothing in the definition marks a field as an image: the value decides, so an input contract only
needs a `blob_ref` field.

- **Where they come from.** Every image reference in the step's resolved inputs, at any depth and inside lists
  (the run input, an earlier step's output, `$item`), is added to the first message after the inputs' JSON, in
  path order. Each image is preceded by a text label with its path and id (`Image inputs.photo (blb_…)`). The JSON
  keeps the reference, so the model can still pass it to a tool.
- **Only inputs.** Tool results stay JSON text: an image reference in a tool's result is not shown to the model.
  Images created by tools during a step come later ([decisions/0017](decisions/0017-images-to-the-model.md)).
- **Checks.** When the context is built each image is read through the object store; its sha256 must match and
  its bytes must have the declared type's file signature. Limits: `IMAGE_MAX_BYTES` per image (default 5 MiB) and
  `IMAGE_MAX_COUNT` per step (default 20). Any failure fails the step with `image_invalid`, before the first model
  call.
- **How they are sent.** As OpenAI-style `image_url` content parts with a base64 `data:` URL, which LiteLLM
  translates for each provider. They are part of the first message, so every turn of the step sends them.
- **Model support.** The model must accept images; the proxy's model list doesn't say which do. A model that
  refuses them fails the call with the proxy's message. There is no publish-time check
  ([open question 19](open-questions.md)).
- **Fake mode** accepts image parts and ignores their content; its decision summary says how many images it was
  given.

### `for_each`

Runs the step once per element of a list, in parallel up to `max_concurrency` (LangGraph `Send`). Inside the step,
`$item` is the element and `$index` its position. The step's output is the list of per-element outputs, in input
order. `on_item_error`: `fail` (default) fails the step if any element fails; `skip` records the error and leaves
`null` in that position.

Use `for_each` whenever every element must be handled. Don't rely on the model to loop over a list itself.

### References

Inputs are literals or references. One syntax, resolved by the runtime before a step runs:

| Reference | Resolves to |
|---|---|
| `$input.<path>` | The run input |
| `$steps.<step_id>.<path>` | The output of an earlier step (a list, for a `for_each` step) |
| `$item`, `$item.<path>` | The current element inside a `for_each` step |
| `$index` | Its position |

Paths are dot-separated field names. A reference to a later step, an unknown step or a field the source schema
doesn't have is rejected when the draft is saved, not at run time.

### Locked steps

The runtime adds these; they show on the canvas as locked nodes and cannot be removed or reordered:

| Locked step | Where | Does |
|---|---|---|
| `load_memory` | Before the first step | Recalls memory for this run's scope and task keys ([06-memory.md](06-memory.md)). Skipped when memory mode is `off`. |
| `validate_output` | After the last step | Validates the run output against `output_schema`; assigns `item_id` and lineage to item collections. |
| `write_episode` | After `validate_output` | Builds the episode from the run's events and writes it. Skipped when memory mode is `off` or `frozen`. |

### Item collections

An output schema marks arrays whose elements are tracked one by one:

```json
"x-item-collections": {
  "diagnoses": {
    "path": "diagnoses",
    "label": "code",
    "match": ["code"],
    "compare": { "evidence_page": "exact", "label": "normalised" }
  }
}
```

`match` and `compare` are the agent's default for feedback (and the same shape as eval scoring). An application's
feedback policy can override them per collection ([06-memory.md](06-memory.md#comparison-settings-agent-default-application-override)).

For each element of a collection, the runtime:

- assigns an `item_id` (stable for the life of the run),
- records **lineage**: which step (and `for_each` index) produced it,
- accepts an optional `memory_used: [memory_id, …]` from the model, which is checked against the memory items actually
  loaded for the run, by `load_memory` or returned by `recall_memory` (unknown ids are dropped and logged), and stored on the item's `run_items` row, not in the output.

Feedback, evals and the run inspector all work per item through these ids.

## Versions, drafts and publishing

```
draft ──save──► draft ──eval run passes gate──► publish ──► version 1.2.0 (immutable)
  ▲                                                              │
  └──────────────── "new draft from version" ◄───────────────────┘
```

- Every agent has at most one **draft**, editable in the UI. Saving validates the definition (schemas, references,
  tools exist, skill versions exist) but does not create a version. A draft is **saved even when it has problems**:
  each problem names its step and field (`inputs.page`, `for_each`, `skill`…) with a severity, so the builder
  marks the node. Errors block publishing; warnings (a model the proxy doesn't list, a deprecated tool) don't.
  The save also returns, per step, the references its inputs may use and their types, which the inspector
  filters by what fits.
- **Publishing** requires an eval run of the draft that meets `eval_gate`. The eval run records the draft's
  `definition_hash`; publish is refused if the draft changed since.
- At publish, tool major versions are resolved to exact versions (the newest present `1.x.y` for `"1"`) and skill
  versions must be published numbers, not `draft`. The stored version is immutable and carries a publish note.
  The proposed version number is `0.1.0` for the first version; after that a major bump when the contract
  changed incompatibly, otherwise a minor bump. The user confirms or changes it; it must be newer than the latest.
  Incompatible means, on top-level fields: input gains a required field, loses a field or changes a field's type;
  output loses a field, stops guaranteeing a required field, or changes a field's type.
- Every model an agent step uses must be listed by the proxy at publish. With `LLM_MODE=fake` there is no list,
  so this check is skipped and the publish dialog says so.
- Versions are never deleted while an application pins them or runs reference them; they can be **deprecated**.
- Playground runs may use the draft or any version. Application runs use the pinned version only. Eval runs use a
  draft snapshot or a version.
- **Copy** creates a new agent whose draft is the source's newest published version (its draft when it has none)
  under the new name and description. The copy has no versions until it is published, and it starts without
  `eval_gate`: eval sets belong to the source and are not copied. Memory, runs, eval runs and feedback are never
  copied. Pinned tool and skill versions stay as they were.
- **Rename** changes the agent's name; its id, versions, runs, eval sets and memory stay with it, and the draft
  takes the new name. Published versions keep the name they were published under inside their (immutable)
  definition; everything else shows the current name. Applications pin agents by name, so a rename is refused
  (`409 agent_in_use`) while any application's draft or version uses the agent. The new name must be free.
- **Delete** archives the agent: it leaves lists, the builder palette and every lookup by name (`404`), and its
  name is free for a new agent. Versions, runs, eval sets, memory and feedback are kept, and its runs still open in
  the inspector. Delete is refused (`409 agent_in_use`, naming the applications) while an application's live
  version runs the agent. Application drafts that use it show a problem on the step, and an application version
  that pins it can no longer be made live (`409 agent_version_missing`). There is no undelete in phase 1.

## How a run executes

1. The worker claims a `run` job and loads the agent version (or draft snapshot). Built graphs are cached by
   `definition_hash`.
2. The graph builder compiles: `load_memory → step 1 → … → step N → validate_output → write_episode`. A `for_each` step
   becomes a fan-out with `Send` and a fan-in.
3. Every node runs inside the event callback, so each model call, tool call and memory access becomes an event.
4. State between steps holds `input`, `steps.<id>.output`, loaded memory, and counters. Large values are stored in
   blob storage and the state keeps a reference.
5. On success the run's output, token totals and status are written; on failure the error, the failing step and the
   last checkpoint are kept so the run can be retried.

## Example: a coder-style agent

One agent step that decides what to read:

```yaml
name: diagnosis
version: 0.1.0
steps:
  - id: find_diagnoses
    type: agent
    skill: { name: diagnosis.er, version: 1 }
    tools:
      - { name: read_page_map, version: "1" }
      - { name: read_page, version: "1" }
      - { name: lookup_code, version: "1" }
    output_schema: { … diagnoses item collection … }
    limits: { max_turns: 12, max_tool_calls: 30 }
    inputs: { document_id: $input.document_id, billed_codes: $input.billed_codes }
```

A full stored example is in [contracts/examples/agent-reader.json](contracts/examples/agent-reader.json).
