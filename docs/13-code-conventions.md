# Code conventions

These rules keep the framework maintainable over years of adding tools, steps and screens. They apply to every
package and to the web app, and CI checks them.

## Small files, grouped by what they do

- **At most 100 lines of code per file.** Blank lines and comment-only lines don't count; docstrings and code do.
  When a file grows past 100, split it by responsibility. Don't just move the overflow into `utils`.
- **Exceptions only when unavoidable.** Each one is listed in `.file-size-allow` at the repo root with its path,
  current size and a one-line reason. The check fails when an exception file grows beyond its listed size, so
  exceptions can't quietly grow. Good reasons: a pydantic model that must mirror a large schema one to one, or a
  single SQL statement. "It was quicker" is not a reason.
- **Not counted:** generated files (TypeScript types from `contracts/`, OpenAPI clients), Alembic migration
  files, lockfiles, JSON/YAML data and fixtures, markdown.
- **Grouped by area, not by kind.** A folder is one area of the domain (`memory/`, `runtime/`, `tools/documents/`,
  `features/evals/`). Inside it, one file holds one thing: a model, a repository, a route group, a component, a
  hook. A reader should find code from the folder name alone.
- **One public surface per folder.** Each folder exposes what others may use through `__init__.py` (Python) or
  `index.ts` (web). Code outside the folder imports only from there, never from its internal files.
- **No grab-bag modules.** There are no `utils.py`, `helpers.ts` or `misc/`. A helper lives in the area that uses it,
  or in a named shared area (`core/ids/`, `web/src/lib/format/`) once two areas need it.

## Python

- Package layout as in [02-architecture.md](02-architecture.md#repo-layout); one-way dependencies.
- One SQLAlchemy model per file under `db/models/`, one repository per aggregate under `db/repositories/`.
- One FastAPI router per resource under `api/routes/` (`agents.py`, `runs.py`…), with request/response models
  next to it in `api/schemas/<resource>.py`.
- Each tool is its own file under `tools/<area>/`.
- Tools: ruff (lint and format), mypy (strict for `core`), pytest. Tests sit beside their package, mirroring its
  folders.

## Web (React)

- React 18, TypeScript (strict), Vite, Tailwind CSS, React Flow (`@xyflow/react`), TanStack Query, React Router.
- Layout:

  ```
  web/src/
  ├── app/            router, providers, shell (left menu, Jump to)
  ├── features/       one folder per area: agents/, builder/, playground/, tools/, applications/, runs/, evals/, memory/
  │   └── <area>/
  │       ├── components/   one component per file
  │       ├── hooks/        data hooks over the API (TanStack Query)
  │       ├── api.ts        calls for this area
  │       └── index.ts      what other features may import
  ├── ui/             shared presentational components (Button, Pill, Drawer, Tabs, EvalRing…), no API calls
  ├── lib/            api client, generated contract types, formatting
  └── styles/         tokens.css (theme) and base.css; no other stylesheets
  ```

- **Styling is Tailwind only.** The design tokens from [10-ui.md](10-ui.md#visual-language) (fonts, paper, ink, the
  accent and the event-kind colours) are defined once as theme variables in `styles/tokens.css`, which generates
  the utilities (`bg-paper`, `text-ink`, `border-event-model`…). Components use utilities, never raw hex values or
  per-component CSS files. A class list that repeats becomes a component in `ui/`, not an `@apply` rule.
- React Flow node and edge types live in `features/builder/nodes/` and `features/runs/graph/`, one type per file,
  styled with the same tokens.
- Tools: ESLint, Prettier, `tsc --noEmit`, Vitest, Playwright.

## The check

`make lint` runs the linters and `scripts/check_file_size.py`, which counts code lines in `*.py`, `*.ts` and `*.tsx`
and enforces the 100-line limit and `.file-size-allow`. CI runs `make lint` on every change.

## Platforms

Tests pass on Linux, macOS and Windows. CI runs the whole suite on Linux and, on macOS and Windows, every test
not marked `db` (their runners cannot host the Postgres container). To keep it that way:

- Join paths with `pathlib`; compare relative paths as `as_posix()`.
- Read and write text with `encoding="utf-8"`; files written for git use `newline="\n"` too.
- No POSIX-only calls (`SIGKILL`, `loop.add_signal_handler` without a fallback, `fork`). To end a process
  abruptly in a test, use `os._exit`.
- Async database code runs on `platform_db.event_loop.loop_factory()`, because psycopg cannot use Windows' default
  loop. The root `conftest.py` does this for tests, and the API is served with
  `uvicorn --loop platform_api.server_loop:new_loop` (uvloop stays on where uvicorn would use it).
