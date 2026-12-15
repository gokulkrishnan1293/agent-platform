# Writing a tool

How to add a tool to `platform_tools`. The design (registry, sync, versions) is in
[docs/04-tools.md](../../docs/04-tools.md); this page is the how-to.

## Checklist

1. Pick an **area**: `src/platform_tools/<area>/` (e.g. `documents/`, `coding/`). New area: add an `__init__.py`
   with a one-line docstring.
2. Add **one file per tool**: `<area>/<tool_name>.py`, at most 100 lines. Shapes shared by several tools in the area
   go in `<area>/<thing>_models.py`; storage helpers in `<area>/<thing>_store.py`.
3. Write the input model, output model and function (template below).
4. Add a test: `tests/<area>/test_<tool_name>.py`.
5. Run `make tools-lock` to record the schemas, then `make lint && make test`.
6. Restart `make dev`: the tool appears in the Tools catalog; check it with **Try it**.

No list to update: every module under `platform_tools` is imported on start.

## Template

```python
"""find_terms@1: the pages of a split document where each term appears."""

from pydantic import BaseModel, Field

from platform_core.registry import ToolContext, tool
from platform_tools.documents import DocumentStore


class FindTermsIn(BaseModel):
    document_id: str = Field(description="A document_id returned by split_document.")
    terms: list[str] = Field(min_length=1, max_length=20, description="Terms to look for, case-insensitive.")


class TermHit(BaseModel):
    term: str
    pages: list[int] = Field(description="1-based page numbers, ascending; empty when the term is absent.")


class FindTermsOut(BaseModel):
    document_id: str
    hits: list[TermHit]


@tool(
    name="find_terms",
    version="1.0.0",
    description=(
        "Return, for each term, the pages of a split document where it appears. Use it to decide which "
        "pages to read with read_page; it does not return page text."
    ),
    tags=["documents"],
)
def find_terms(inp: FindTermsIn, ctx: ToolContext) -> FindTermsOut:
    documents = DocumentStore(ctx.store)
    meta = documents.meta(inp.document_id)  # raises ToolError("not_found") for an unknown id
    texts = [documents.page_text(inp.document_id, n).lower() for n in range(1, meta.page_count + 1)]
    hits = [
        TermHit(term=t, pages=[n for n, text in enumerate(texts, 1) if t.lower() in text]) for t in inp.terms
    ]
    ctx.log("found terms", document_id=inp.document_id, terms=len(inp.terms))
    return FindTermsOut(document_id=inp.document_id, hits=hits)
```

The function must take exactly `(inp, ctx)`, with a pydantic model for `inp` and for the return type; the
decorator refuses anything else at import time.

## Input and output

The JSON Schemas of the two models **are** the tool's contract: the model sees the input schema as the tool's
arguments, the builder checks step references against both, and **Try it** builds its form from the input.

- **Describe every field that isn't obvious** with `Field(description=…)`. The description reaches the model and
  the UI form. Say units, ranges, and where the value comes from ("a document_id returned by split_document").
- **Constrain in the schema, not in code**: `ge`, `le`, `min_length`, `max_length`, `Literal[...]`, enums. Invalid
  input then fails with `invalid_input` before your function runs, and the model sees the limits.
- **Optional means `X | None = None`** with a description of what "absent" does.
- **Files come in as `BlobRef`** (`platform_core.definitions.common`). Read them with `ctx.read_blob(ref)`, which
  checks the checksum. Try it shows a `BlobRef` field as a file picker.
- **Return references and short summaries, not bulk text.** Ids, counts, page numbers; let another tool fetch the
  detail. Large tool output fills the model's context and costs tokens on every later turn.
- **Echo the key ids** of the input in the output (`document_id`), so later steps can reference them.
- **Stable shapes.** Output fields are part of the contract; renaming or removing one is a major version.
- **Nothing domain-specific in the field names of generic areas.** Domain words belong in domain areas.

## Description

`description` is written for the model, not for developers. Say, in one or two sentences:

1. what it returns,
2. when to use it (and what to use first or after),
3. what it does not do, if the model might expect it to.

## Context

`ctx: ToolContext` is all a tool may touch. No globals, no environment variables, no direct database access.

| Member | Use |
|---|---|
| `ctx.store` | The object store: `put(key, bytes)`, `get(key)`, `exists(key)`. Keep keys under your area's prefix (`documents/…`). |
| `ctx.read_blob(ref)` | An uploaded file's bytes, checksum verified. |
| `ctx.log(message, level="info", **data)` | Writes a `log` event to the run. Log what you did, with ids, not the data. |
| `ctx.deadline.remaining()` | Seconds left. Long loops check it and stop cleanly. |
| `ctx.run_id`, `ctx.application_id` | The calling run and application; `None` in tests and outside a run. |

## Errors

Raise `ToolError(code, message, details=None)` for failures the caller should see. `code` is a short stable
`snake_case` word; `message` says what was wrong in a sentence the model can act on.

| Code | Raised by |
|---|---|
| `invalid_input`, `invalid_output`, `tool_timeout`, `tool_failed` | The platform (schema mismatch, deadline, unexpected exception). |
| `not_found`, `checksum_mismatch` | `ctx.read_blob`, and tools for unknown ids. |
| Your own (e.g. `unsupported_document`) | Your tool, for expected failures. Document them in the docstring. |

Any other exception becomes `tool_failed` with the exception text: prefer a `ToolError` with a clear message.

## Settings on `@tool`

| Argument | Default | Notes |
|---|---|---|
| `name` | required | `^[a-z][a-z0-9_]*$`, a verb phrase: `read_page`, `lookup_code`. |
| `version` | required | Semver. Start at `1.0.0`. |
| `description` | required | For the model; see above. |
| `tags` | `()` | The area name, plus e.g. `feedback mapper`. Used to group the catalog and palette. |
| `side_effects` | `"none"` | `"external"` if it calls an outside service. |
| `timeout_s` | `30` | Raise only when the work needs it. |
| `deprecated` | `False` | Still runs; the builder warns (`tool_deprecated`) on steps that use it. |

`async def` is allowed and preferred for I/O-bound tools; sync tools run in a worker thread.

## Tests

Use the fixtures in `tests/conftest.py`: `ctx` (a context on a temporary store), `put_blob`, `call(name, args,
ctx)` (goes through the real registry and validation), and `sample_document`.

```python
def test_find_terms(ctx: ToolContext, sample_document: str) -> None:
    out = call("find_terms", {"document_id": sample_document, "terms": ["troponin"]}, ctx)
    assert out["hits"] == [{"term": "troponin", "pages": [3, 4, 5]}]
```

Cover the happy path, each `ToolError` code you raise, and one invalid input.

## Changing a tool

| Change | Do |
|---|---|
| Fix with no schema change | Edit in place. The catalog flags the changed code hash. |
| New optional input field, new output field | Bump minor (`1.1.0`), `make tools-lock`. |
| Anything that breaks callers | New major **beside** the old: a second function `name@2.0.0` in `<tool_name>_v2.py`. Keep v1 until no published agent uses it. |
| Retire | `deprecated=True`; remove only when nothing uses it (removed tools show as `missing`). |

`make tools-lock` refuses to change the locked schemas of an existing version: if the test fails after you edited
a model, bump the version.
