# Agent Platform — specification

Version 0.4 · 14 December 2026 · Status: draft for review

This folder is the source of truth for what we build. It supersedes `archive/SPEC_v2.md`.
Change the spec in the same pull request as the code it describes.

## How the spec is organised

| File | What it covers | Changes when |
|---|---|---|
| [01-overview.md](01-overview.md) | Goal, scope, users, how we know phase 1 worked | Scope changes |
| [02-architecture.md](02-architecture.md) | Components, tech stack, repo layout, local setup | A component or dependency changes |
| [03-agents.md](03-agents.md) | Agent definition, steps, versions, draft → publish, how a run executes | The agent model changes |
| [04-tools.md](04-tools.md) | Tools as Python functions, registry, versions | The tool model changes |
| [05-skills.md](05-skills.md) | Skills as versioned markdown | The skill model changes |
| [06-memory.md](06-memory.md) | Memory scopes, kinds, write and read paths, delayed feedback | The memory model changes |
| [07-evaluation.md](07-evaluation.md) | Eval sets, scorers, eval runs, the publish gate | The eval model changes |
| [08-runs-and-events.md](08-runs-and-events.md) | Run lifecycle, jobs, event log, streaming | Run or event shape changes |
| [09-applications.md](09-applications.md) | Applications: workflows of pinned agents and tools, versions, memory, feedback policy | The application model changes |
| [10-ui.md](10-ui.md) | Screens and interaction rules | UI structure changes |
| [11-data-model.md](11-data-model.md) | Postgres tables | Any migration |
| [12-api.md](12-api.md) | HTTP API | Any endpoint changes |
| [13-code-conventions.md](13-code-conventions.md) | File size limit, grouping, Python and web layout, styling | A convention changes |
| [roadmap.md](roadmap.md) | Build slices, each with a "done when" check | Plans change |
| [open-questions.md](open-questions.md) | Decisions not yet made, with the default we use until then | A question is asked or answered |
| [contracts/](contracts/) | JSON Schemas and examples: the machine-readable contracts | Any contract changes |
| [decisions/](decisions/) | One record per decision, including what it replaced | A decision is made or reversed |
| [archive/](archive/) | The input documents this spec was refined from | Never |

Rules for keeping it maintainable:

- **Contracts are code.** `contracts/*.schema.json` is what the pydantic models and the TypeScript types must match;
  tests check that they do. Prose describes, schemas decide.
- **One meaning per term.** Use the glossary below. A new term goes into the glossary in the same change.
- **History lives in `decisions/`.** Docs describe the current design only. When a decision changes, write a new
  record that supersedes the old one; don't leave "superseded" notes in the docs.
- **Open questions carry a default.** Nothing blocks the build while a question is open.
- **Small files.** Code files stay under 100 lines of code, grouped by area ([13-code-conventions.md](13-code-conventions.md)).

## Principles

1. **Generic core, domain at the edge.** The core knows agents, steps, tools, skills, memory, runs and evals. It does
   not know what a diagnosis, a page type or a payer is. Domain knowledge lives in tools, skills, contracts and
   application config. Test: would it still make sense for an agent that reviews invoices? If not, it is not core.
2. **Agents are data, tools are code.** Agent definitions and skills are rows in Postgres, edited in the UI and
   versioned. Tools are Python functions in the framework, registered and versioned with the release.
3. **Deterministic where possible.** If the model never has to decide whether something runs, it is a tool step,
   not a tool call.
4. **Every run is fully observable.** Every step, model call, tool call and memory read is an event.
5. **Nothing goes live untested.** Publishing an agent version requires a passing eval run.
6. **Memory never leaks.** Memory belongs to one scope (an agent's playground or one application) and never flows
   between scopes. Lessons that hold everywhere travel as skill changes in a new agent version.

## Glossary

| Term | Meaning |
|---|---|
| **Agent** | A named, versioned definition: input and output contracts, model settings, a linear list of steps, a memory policy. Stored in Postgres. |
| **Agent version** | An immutable, published snapshot of an agent (`reader@3.0.0`). Runs always use a version. The editable copy is the **draft**. |
| **Step** | One entry in an agent's step list (a **tool step** or an **agent step**), or in a workflow (a tool step, or an agent step that runs a pinned agent version). |
| **Tool step** | A step that calls one tool, always, with inputs mapped from earlier steps. No model involved. |
| **Agent step** | A step where a model, given a skill and a set of allowed tools, calls tools in a loop until it submits an output that matches the step's output schema. |
| **`for_each`** | A step setting that runs the step once per element of a list, in parallel up to a limit. |
| **Locked step** | A step the runtime always adds and config cannot remove: load memory, validate output, write episode. |
| **Tool** | A deterministic Python function with typed input and output, registered with a name and version. Usable as a tool step or as a tool an agent step may call. |
| **Skill** | Versioned markdown instructions for an agent step. Stored in Postgres. |
| **Contract** | A JSON Schema for an agent's input or output, or a step's output. |
| **Item collection** | An array in an agent's output whose elements are individually tracked (`item_id`, lineage, `memory_used`), reviewed and diffed. Declared in the output schema. |
| **Application** | A consumer of agents, built like an agent: a workflow whose agent steps pin agent versions. Owns those agents' memory; each agent step has a feedback policy. Versioned like an agent. |
| **Application version** | An immutable, published snapshot of an application's definition (`appeal@0.2.0`). One version is **live**; runs use it. The editable copy is the draft. |
| **Workflow** | An application's list of agent steps and tool steps, run in order or in parallel as `after` says. |
| **`after`** | A workflow step setting: the steps it waits for. Omitted means the previous step; several means a join. |
| **Child run** | The run of one agent inside a workflow run. An ordinary agent run with a parent. |
| **Playground** | The place in the UI to run a draft or published agent by hand. Has its own memory scope per agent. |
| **Run** | One execution of one agent version, or of one application version's workflow, on one input, in a mode: `playground`, `application` or `eval`. |
| **Job** | A unit of background work in the Postgres job queue: run, feedback, eval, promotion. |
| **Event** | One recorded thing that happened in a run. |
| **Memory scope** | Who a memory item belongs to: `playground/<agent>` or `app/<application>/agent/<agent>`. |
| **Episode** | A memory item written by code after every run: what kind of task it was and how the agent worked it. |
| **Correction** | A memory item written from feedback: what the agent returned, what was right. |
| **Lesson** | A memory item about how to work ("re-read handwritten MAR pages at higher resolution"). |
| **Fact** | A memory item about the domain ("at facility A, SOB means shortness of breath"). |
| **Feedback** | The final answer for a case, sent later by the consuming system; diffed against the agent's output. |
| **Feedback policy** | Per-application config: how feedback is keyed, mapped, matched and compared. |
| **Comparison engine** | The one piece of code that pairs and compares items. Used by both feedback and evals. |
| **Eval set / eval case** | A named set of inputs with expected outputs, owned by an agent. |
| **Scorer** | The rules that turn a comparison into a score; built in, or a tool. |
| **Reference application** | ER appeal review: the first application, used to prove the platform is generic. |
