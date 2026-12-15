# 4. Tools

A tool is a deterministic Python function in the framework. It is written once and used two ways: as a **tool step**
(always runs) or as a tool an **agent step** may call (the model decides). How-to with a template and checklist:
[packages/tools/README.md](../packages/tools/README.md). Contract:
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
- **`ToolContext`** gives the tool what it may touch: `run_id`, `application_id`, `store` (the object store, see
  below), `read_blob(ref)` (an uploaded file's bytes, checksum verified), `log(message, level=…, **data)` (writes a
  `log` event) and `deadline` (`remaining()` seconds). Tools never read globals or environment variables directly.
- **Deadline.** Each tool has a `timeout_s` (decorator, default 30). A call that runs past it fails with
  `tool_timeout`. Sync tools run in a worker thread; a timed-out sync call is abandoned, not killed, so long work
  should check `ctx.deadline.remaining()`.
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
| `code_changed_at` | set when sync sees a different `code_hash` for the same `name@version` |

Discovery is automatic: `platform_tools.load()` imports every module under the package, so a new tool file is
picked up on the next start with no list to update. Sync runs inside one transaction under a Postgres advisory
lock, so API and worker starting together don't race. If the database can't be reached at startup, the API logs it
and starts anyway (`/health` reports the database).

The UI's Tools catalog and canvas palette read this table. "Try it" calls the tool through the API with a form
generated from `input_schema`; those calls are logged as events of a `tool_test` run. Tool calls are short and
deterministic, so the API runs a test itself, synchronously, under the tool's deadline: it writes the run
(`mode: tool_test`, naming the tool instead of an agent), a `run_started`, one `tool_call` and a `run_finished`
event, and returns the output. Any object field shaped like a blob reference (`blob_id` + `sha256`) is shown as a
file picker that uploads through `POST /blobs`.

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
- **Schema lock.** `packages/tools/tools.lock.json` holds a hash of each `name@version`'s input and output schemas.
  A test fails when a registered tool's schemas differ from its locked entry, or when a tool has no entry.
  `make tools-lock` adds new versions and drops removed ones, and refuses to change an existing entry: change the
  schema, bump the version.

## Where tools live

`packages/tools/src/platform_tools/<area>/`. Areas group tools, e.g. `documents/` (split, render, read page, page map,
validate evidence) and `coding/` (lookup code) for the reference application. A tool area may own reference data it
needs (a code set, a taxonomy); reference data is read through tools, never loaded into memory.

## Storage

Tools see one **object store** (`platform_core.storage.ObjectStore`): `put(key, bytes)`, `get(key)`, `exists(key)`.
In development it is a directory (`BLOB_DIR`); S3 later, behind the same interface. Uploaded files live at
`blobs/<blob_id>`, with a `blobs` row holding sha256, size and mime. A tool area keeps its own data under its own
prefix (`documents/…`). Rows hold references and checksums, never the bytes.

## Document tools (`documents/`)

The first area, generic to any document-reading agent. A document is a PDF with a text layer; scanned pages and
vision rendering (`render_page`, `rerender_page`) come later.

| Tool | Input | Output |
|---|---|---|
| `split_document@1` | `document` (blob reference to a PDF) | `document_id` (new `doc_…`), `page_count`, `pages`: `{page, chars}` per page |
| `read_page@1` | `document_id`, `page` | `document_id`, `page`, `text`, `chars` |
| `read_page_map@1` | `document_id`, `term?` | `document_id`, `page_count`, `pages`: `{page, page_type, author_role}`, `term_pages` (case-insensitive) |

Storage: `documents/<document_id>/meta.json` (source blob, page count) and `documents/<document_id>/pages/<n>.txt`.
`page_type` and `author_role` are empty until a page map is written by the reader agent's `build_page_map` step
(slice 4); the labels are whatever that agent's contract says, never fixed in code.

A synthetic sample, `data/samples/er-record-sample.pdf`, is built by `scripts/make_sample_document.py` from made-up
text. No real patient data.
