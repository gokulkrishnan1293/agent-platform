# 5. Skills

A skill is markdown instructions for an agent step: what to look for, where it usually is, how to decide. It is the
main way an agent's behaviour changes. Contract: [contracts/skill-version.schema.json](contracts/skill-version.schema.json).

## Model

- A **skill** has a `name` (dotted slug, e.g. `diagnosis.er`), a description and an owner. It is independent of agents:
  several agent steps may use the same skill.
- A **skill version** is an integer (`1`, `2`, …) with the markdown `body`, a `sha256` of the body, a change note,
  author and time.
- Each skill has at most one **draft** version, editable. Publishing the draft freezes it; published versions are
  immutable.
- An agent step references an exact published version, or the skill's draft while the agent itself is a draft.
  Publishing an agent requires every skill it uses to be published.

## In the UI

- Markdown editor with preview, version list, and a diff between any two versions.
- "Used by": which agent versions use each skill version.
- From any run, "open the skill version this step used".
- Compare: run the same input on the agent with skill vN and vM side by side (playground) or on an eval set
  ([07-evaluation.md](07-evaluation.md)).

## How the runtime uses a skill

The agent step's system message is: platform preamble (fixed, versioned with the core) + skill body. The skill
`sha256` is recorded on every model-call event, so any output can be traced to the exact instructions that produced it.

## Writing guidance (kept short on purpose)

A skill says what evidence to look for, how to decide, and where it usually is. It does not repeat the output schema
(the runtime gives the model the schema through `submit_output`) and does not list tools (the model sees them).
