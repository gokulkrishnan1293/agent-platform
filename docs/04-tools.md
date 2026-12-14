# 4. Tools

A tool is a deterministic Python function in the framework. It is written once and used two ways: as a **tool step**
(always runs) or as a tool an **agent step** may call (the model decides). Contract:
[contracts/tool-definition.schema.json](contracts/tool-definition.schema.json).

## Writing a tool

```python
from platform_core.registry import tool, ToolContext
from pydantic import BaseModel

class ReadPageMapIn(BaseModel):
    document_id: str
    term: str | None = None

class ReadPageMapOut(BaseModel):
    pages: list[PageSummary]

@tool(
    name="read_page_map",
    version="1.0.0",
    description="Return page types, and the pages where a term appears.",
    tags=["documents"],
)
def read_page_map(inp: ReadPageMapIn, ctx: ToolContext) -> ReadPageMapOut:
    ...
```

- **Input and output are pydantic models.** Their JSON Schemas are the tool's contract. The model sees the input
  schema and `description` as the tool's arguments; the step builder uses both schemas to check references.
- **`description` is written for the model.** It says what the tool returns and when to use it.
- **`ToolContext`** gives the tool what it may touch: `run_id`, `application_id`, blob storage, a logger that writes
  events, and a deadline. Tools never read globals or environment variables directly.
- Tools return **references and short summaries, not bulk text**. A tool that reads a 300-page document returns a
  page list, not 300 pages.
- Tools may be `async`. A tool that calls an outside service declares `side_effects: "external"`; the default is
  `"none"` (pure function of input and stored data).

## Registry and sync

On startup, API and worker import `platform_tools`, which registers every decorated function. The registry is then
synced to the `tools` table:

| Column | From |
|---|---|
| `name`, `version` | decorator |
| `description`, `tags`, `side_effects` | decorator |
| `input_schema`, `output_schema` | pydantic models |
| `code_hash` | hash of the function source |
| `status` | `active`, `deprecated` (decorator flag), or `missing` (in the table, no longer in code) |

The UI's Tools catalog and canvas palette read this table. "Try it" calls the tool through the API with a form
generated from `input_schema`; those calls are logged as events of a `tool_test` run.

Only an agent step's listed tools are offered to the model. A tool step can call any active tool.

## Versions

Tools use semver.

- **Patch or minor** (a fix, a new optional input field, a new output field): bump the version in place. Existing
  agents keep working.
- **Major** (input or output changes incompatibly): register the new major **beside** the old one, e.g.
  `split_document@1` and `split_document@2` as two functions. Keep the old one until no published agent version uses it.
- Agent drafts reference a major (`"1"`); publishing resolves it to the exact version present at that moment, recorded
  in the agent version.
- A tool marked **missing** blocks running and publishing any agent version that uses it, with an error naming the tool.
- The same `name@version` with a different `code_hash` is allowed (code was edited without a bump) but flagged in the
  catalog; CI fails if a tool's schemas changed without a version bump.

## Where tools live

`packages/tools/platform_tools/<area>/`. Areas group tools, e.g. `documents/` (split, render, read page, page map,
validate evidence) and `coding/` (lookup code) for the reference application. A tool area may own reference data it
needs (a code set, a taxonomy); reference data is read through tools, never loaded into memory.
