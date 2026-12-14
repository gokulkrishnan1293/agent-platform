# Medical Record Intelligence — Agent Platform Specification

Version 0.2 · 10 December 2026 · Status: draft for build
Supersedes v0.1 (3 December 2026). Covers every decision made in the design conversation, what is
built, and what is still open. Where a later decision replaced an earlier one, the earlier one is
noted as **superseded** so the history is not lost.

Companion deliverables
- `medical-record-intelligence.zip` — monorepo: platform core, Reader agent, API, React UI (uv workspace)
- `agent-platform-web.zip` — React front end (pre-integration copy)
- `agent-platform-demo.html` — single-file clickable demo of every screen
- Design canvas (claude.ai artifact) — artboards: Main, Learning, Impact, AgentStudio, CardOptions,
  CardSamples, RegisterAgent, AppStudio, RunInspector, FlowViews

---

## 1. Purpose and the idea

Build a platform of reusable, evidence-grounded agents that read medical records, plus the tools to
build, test, compose, observe and improve them.

- **First application: ER coding / Appeal review.** For every billed code on a downcoded or denied
  claim, find supporting evidence in the record, and find services, procedures, drugs and diagnoses
  the coder missed, so reviewers can decide whether to appeal (overturn) or accept (uphold).
- **What the MVP must prove:** agent memory makes the system smarter over time. Runs with memory
  should need fewer steps, fewer follow-up page fetches and fewer corrections than runs without it,
  measured on the same claims (memory on vs off).
- **The UI must feel agentic:** show what each agent did, which pages it read, which tools it called,
  which memories it used and why it decided what it decided.

### Goals
- Agents are standalone, versioned and reusable across applications.
- Every finding links to source evidence (page, quote, author role).
- Every run is fully observable: steps, tool calls, pages read, memory used, decisions.
- Agents improve from reviewer feedback, their own run traces and appeal outcomes, behind eval gates.
- One UI with two studios: **Agent Studio** (build, test, train agents) and **Application Studio**
  (compose agents into applications, run, review).

### Non-goals (MVP)
- Agents do not diagnose; they extract documented facts.
- No automatic production changes without passing evals.
- No bounding boxes (§8.3).
- No dollar billing value on cards (no cost data in source data, §15.1).
- No multi-tenant billing, SSO federation or compliance certification.
- No real PHI in development: synthetic samples only.

---

## 2. Users

| User | Needs |
|---|---|
| Appeal reviewer / medical coder | Run a claim, see the recommendation, check evidence, correct findings |
| Agent engineer | Build/register agents, test in playground, inspect runs, tune graphs and skills, review evals |
| Platform lead | Compose applications, pin versions, approve lessons, promotions and shared memory |
| Ops | Health, latency, tokens, errors |

---

## 3. Glossary

| Term | Meaning |
|---|---|
| Agent | A LangGraph agent served over A2A, with a contract, skills, tools and graph. Stateless in Agent Studio (§9) |
| Generic agent | An agent defined purely by config: model + skill + tools + output schema + limits, run by the shared generic runtime (§5.6) |
| Pipeline agent | An agent whose steps are fixed Python code that makes model calls itself, e.g. the Reader (§5.6) |
| Application | A composition of pinned agent versions, input mapping, overlays, cross-agent rules, its own memory and budgets |
| Contract | JSON Schema for an agent's input and output |
| Skill | Versioned instruction text (prompt) for an agent; the main way an agent's behaviour changes |
| Tool | A capability the model chooses to call (MCP Gateway or local Python) |
| Pipeline step | A step the agent never has to decide to run; Python runs it |
| Core graph | The agent's own investigation graph: steps, branches, mandatory nodes |
| Overlay | Application-specific additions to an agent's core graph; cannot remove mandatory nodes |
| Page map / page index | Reader output: page types, sections, authors, entities, reverse index of terms → pages |
| Run | One execution of an application (or one agent) on one document |
| Event | One recorded step in a run |
| Session | An A2A session used by the playground; context persists across runs in it |
| Lesson | A generalised, de-identified learning stored in memory |
| Promotion | Moving a confirmed lesson to app-shared memory, or turning it into a skill/graph change in a new agent version |

---

## 4. Architecture

```
React UI ──/api──► FastAPI control plane ──► Postgres (+pgvector)      (local dev: DATA_DIR files)
                     │        │                    ▲
                     │        └── SSE events ──────┘
                     ▼
             Orchestrator (per application)
                     │  A2A JSON-RPC message/send (run_id + session id)
   ┌─────────────────┼──────────────┬──────────────┬─────────────┐
 Reader          Diagnosis       Service          MAR         Summary / Recommendation
 (pipeline)      (generic agents: skill + tools + schema)
   │                 │              │              │
 vision model     MCP Gateway tools: get_page, search_page_map, code lookups, validate_evidence, recall_memory
 via LiteLLM
   │
 S3 (files, page images, page markdown, large payloads)
```

### 4.1 Components

| Component | Technology | Notes |
|---|---|---|
| Front end | React 18, TypeScript, Vite, React Router (HashRouter), TanStack Query, @xyflow/react | Built and wired to API for Reader |
| Control plane API | FastAPI | Built: uploads, sessions, runs, SSE (§13) |
| Agents | LangGraph, served as A2A servers (port 9000) | Reader built |
| Model access | **LiteLLM** (proxy base URL + model names) | Mock client for dev; user adds base URL/models later |
| Auth to models | Okta client-credentials token → bearer to LiteLLM proxy (user's `agent_test` repo) | Token cached and refreshed |
| Hosting | Amazon Bedrock AgentCore Runtime | Agent card at `/.well-known/agent-card.json`, `/ping` |
| Tools | AgentCore Gateway (MCP) + local Python | Per-agent allow list |
| Database | Postgres (Aurora/RDS) + pgvector | Registry, events, memory, checkpoints |
| Files | S3, KMS-encrypted | Passed by reference only |
| Observability | OpenTelemetry → AgentCore Observability / CloudWatch | Product views read Postgres events |

### 4.2 Deployment stance
- Each agent is its own runtime (A2A server, own Dockerfile, own version). For MVP they may share
  hosting; contracts and versions are built as if separate.
- Option under discussion (§5.7): one shared runtime serving all **generic** agents by id, separate
  runtimes for **pipeline** agents.
- Local dev: `make dev` runs Reader :9000, API :8000, UI :5173 sharing one `DATA_DIR`. Later: docker
  compose with Postgres + pgvector and MinIO.

### 4.3 A2A addresses
- Local: `http://localhost:9000/` (JSON-RPC `message/send`), card at
  `http://localhost:9000/.well-known/agent-card.json`, health `/ping`.
- AgentCore: `POST https://bedrock-agentcore.<region>.amazonaws.com/runtimes/<escaped ARN>/invocations/?qualifier=<alias>`
  with SigV4 or OAuth bearer and header `X-Amzn-Bedrock-AgentCore-Runtime-Session-Id`.
- UI handle format: `mar@1.4.0 · prod` (agent @ version · alias).

---

## 5. Agents

### 5.1 Multi-agent vs one agent with playbooks
- Decision: **separate agents** (Reader, Diagnosis, Service, MAR, Summary/Recommendation), each with
  its own contract, version, evals and memory inside an application, talking over A2A.
- Within an agent, variations are **skills** (playbooks/instructions), not new agents.
- Reasons: independent versioning and evals, reuse across applications, parallel runs, clear
  per-agent observability and cost. A single agent with many playbooks is simpler but mixes
  responsibilities, memory and evals.

### 5.2 Agent catalogue (MVP)

| Agent | Kind | Purpose | Inputs | Output | Tools |
|---|---|---|---|---|---|
| Reader (Extractor) | pipeline | Read every page with a vision model; page types, sections, entities, page map | `file` or `document_id` | document_id, pages, page map, coding-priority and low-confidence pages, tokens | none chosen by the model; Python pipeline |
| Diagnosis | generic | Documented diagnoses, assertion status, history | `document_id`, page map, `billed_codes?` | facts with ICD-10, evidence, gaps | `get_page`, `search_page_map`, `lookup_icd`, `validate_evidence`, `recall_memory` |
| Service / Coder | generic | Orders vs performed services, procedures, labs, imaging, missed charges | same | services with CPT, evidence, possible missed | `get_page`, `search_page_map`, `lookup_code`, `validate_evidence`, `recall_memory` |
| MAR | generic | Medications given vs ordered: dose, route, time, NDC/J-code | same | medications with codes, evidence, gaps | `get_page`, `search_page_map`, `lookup_ndc`, `validate_evidence`, `recall_memory` |
| Summary / Recommendation | generic | Presentation, assessment, treatment, outcome; appeal argument | agent outputs, page map | sections with evidence; recommendation | `get_agent_outputs`, `get_page`, `recall_memory` |

Example MAR/coder output (from the user's coder agent): `date_of_service`, `datetime_of_service`,
`date_ordered`, `completed`, `performer`, `location`, `time_spent`, `route`, `form`, `ndc`,
`dosage_amount`, `dosage_unit`, `administration_status`, `tags`, `confidence`,
`extraction_rationale`, evidence quotes with page numbers.

### 5.3 Reader (built)
- **Page-by-page work is driven by Python, not by the model choosing tool calls.** Python makes one
  vision call per page. (v0.1 said "OCR pipeline, zero tokens" — **superseded**: Reader now uses a
  vision LLM per page.)
- LangGraph: `ingest → fan_out (Send per page) → extract_page → check_quality → route_after_quality
  (retry once at 300 dpi if confidence < 0.8) → build_map`. `max_concurrency` limits parallel calls.
- Files accepted: PDF, multi-page TIFF, PNG, JPEG. Type sniffed by magic bytes, size/page limits,
  encrypted/corrupt files rejected before work starts (`FileRejected` → a "File rejected" gap event).
- Pages rendered with pypdfium2/PIL, max side 2200 px.
- One vision call per page returns a validated `PageResult`: page type, sections, author role,
  entities (incl. medications), markdown, confidence. Parse errors recorded, not fatal.
- Page map: reverse index from entities and headings to pages; coding-priority and excluded pages.
- Storage keys: `documents/<id>/source.ext`, `pages/<n>.png`, `pages/<n>.v<iteration>.md` (each
  re-read writes a new version), `page_map.json`, `meta.json`.
- Prompt version `reader.extract.v1`; agent version `0.1.0`.
- Mock mode: scripted 14-page REC-2291 fixtures; page 12 returns confidence 0.71 then 0.88 on retry,
  to show the follow-up path. `MOCK_LATENCY_S` slows it to watch streaming.
- A2A server: FastAPI, `message/send`, takes `metadata.run_id` (validated `run_[a-z0-9]{6,32}`), runs
  in a thread pool, errors −32700 / −32601 / −32602 / −32001, returns text + data parts with run_id and
  session_id.

### 5.4 Page taxonomy (ontology)
~45 page types, versioned, with `unknown`. Groups: Administrative, Arrival/triage, Provider
documentation, Nursing, Orders and results, Medication (MAR), Other clinical, Disposition,
Non-content. Each page/section carries `author_role` (MD, PA/NP, RN, RT, EMS), `signed`,
`date_of_service`, `this_visit | outside_facility`, confidence. Granularity comes from extracted
entities, not more page types.
- Coding-priority pages: critical care time, sedation, procedures, ECG interpretation, infusion
  start/stop, MDM, MAR.
- Excluded as diagnosis evidence: nursing notes, risk screens, EMS, outside records.
- Which agent reads what: the page map tells each agent which pages to open first (e.g. MAR → MAR,
  nursing flowsheet, orders; Diagnosis → physician notes, MDM, discharge).

### 5.5 Pipeline vs tool rule
If the agent never has to decide whether to call it, it is a pipeline step, not a tool. Tool results
return references and short summaries, never raw document text in bulk.

### 5.6 Generic agents vs pipeline agents
- A **generic agent** = LangGraph loop: load memory → model chooses tool calls → validate output →
  evidence check → write memory. Configured by model, skill, tools, output schema, limits.
- Fits Diagnosis, Service/Coder, MAR, Summary: they decide which pages to open, cite evidence and
  return structured output.
- Does not fit the Reader: every page the same way, fixed order; a tool loop could skip pages and
  costs more. Reader stays a **pipeline agent** with the same contract, card and event log.
- Mandatory steps config cannot remove: memory load, output schema validation (retry on fail),
  evidence check (every finding cites a real page), memory write. Limits: max turns, max page
  fetches, token budget.

Config shape:
```yaml
name: mar-agent
version: 0.1.0
kind: generic            # or pipeline
model: { name: claude-sonnet-5, effort: medium }
skill: mar.prompt
tools: [get_page, search_page_map, lookup_ndc, recall_memory]
output_schema: schemas/mar_output.json
limits: { max_turns: 12, max_page_fetches: 20 }
```

### 5.7 Agents as database entries
Generic agents are data, so they can live in Postgres and be created/edited in Agent Studio.

| In the database | Stays in code |
|---|---|
| Agent definition (model, effort, limits, kind) | Tool implementations |
| Skill text, versioned with content hash | Generic agent runtime (core graph) |
| Tool list (by tool id) | Pipeline agents (Reader) |
| Output schema (JSON) | Mandatory steps (memory, evidence check) |
| Eval results per version | |

Tables: `agents` (id, name, kind, owner, status), `agent_versions` (agent_id, version, model,
skill@version, tools[], output_schema, limits, created_by, published_at — **immutable once
published**), `skills` (id, version, text, hash), `tools` (id, version, schema, endpoint),
`app_agents` (app_id, agent_id, pinned version), `eval_runs`.
- Runtime loads `agent_id@version` at run start and caches it; every event records version and skill hash.
- Draft → evals → publish; apps pin only published versions.
- Implemented via `DbAgentConfigProvider` / `DbSkillProvider` beside the file providers.
- Open: one shared runtime for generic agents vs one per agent; DB vs Git as source of truth
  (suggested: DB as source with YAML export for review/backup); evals required before publishing
  prompt changes, with audit of who changed what.

---

## 6. Applications

An application is `applications/<id>/app.yaml` plus overlays and evals:
- pinned agent versions (exact, e.g. `mar: 1.4.0`); apps choose when to upgrade
- pipeline order and input mapping (e.g. `page_map_ref ← reader.page_map_ref`)
- overlays per agent; cross-agent rules (run in **Reconcile**)
- the application's own memory (§9); budgets (tokens, time per claim); output schema; access

### 6.1 Appeal review (MVP application)
Pipeline: claim file → Reader → (Diagnosis ‖ Service ‖ MAR) → Reconcile → recommendation
(`Overturn likely | Uphold likely | Needs review`, with evidence).

Cross-agent rules:
1. Every given drug links to a documented condition, or is flagged.
2. Every order has a performed service, or becomes a gap.
3. Every billed code has evidence from at least one agent, or the claim is marked weak.

Overlays: Reader — flag claim pages (UB-04, itemized bill); Diagnosis — payer MDM check; Service —
payer bundling rules; MAR — compare to billed J-codes.

---

## 7. Knowledge graphs
- **Core graph** owned by the agent, versioned with it. Node kinds: Mandatory, Step, Branch (condition).
- **Overlay** owned by the application: may add nodes, reorder, toggle optional checks. May not
  remove mandatory nodes. Merged at run start; both versions pinned to the run.
- Graphs guide attention; they never establish a diagnosis.
- Stored as tables (`kg_nodes`, `kg_edges`), recursive CTE traversal; no graph database in MVP.
- Knowledge graph lives with the agent (core) and the application (overlay), not only one of them.

---

## 8. Evidence

### 8.1 Evidence record
`{ document_id, page, page_type, author_role, quote, char_start, char_end, markdown_version }`

### 8.2 Validation
`validate_evidence` rejects evidence whose quote does not occur on the cited page (normalised
whitespace, hyphens, ligatures; fuzzy fallback). Unmatched evidence is never shown as final.

### 8.3 Display
- Model responses return **exact text**, no bounding boxes (decision: bounding boxes removed).
- Highlighting is on the **page markdown**, not on the original image: insert `<mark>` at offsets in
  the stored markdown before rendering. Original page image available beside it to catch read errors.
- Low-confidence pages flagged on the evidence.

---

## 9. Memory (final decision)

### 9.1 Principle
- **Agents are standalone and stateless in Agent Studio.** An agent there is a clean template:
  graph, skills, tools, contract, version. Playground runs use run memory only and leave nothing behind.
- **Agents build memory only within an application.** Linking an agent into an app creates an empty
  memory for that agent in that app. Two apps using the Reader each get their own Reader memory, so
  they never conflict or leak.
- **Lessons that hold everywhere do not travel through memory.** They become a skill/prompt (or
  graph) change in Agent Studio, released as a new agent version; apps take it when they upgrade.

Superseded on the way here: (a) per-agent core memory travelling with the agent across apps;
(b) core + per-app overlay memory; (c) agent-only memory with tags. All replaced by the model below.

### 9.2 Scopes

| Scope | Belongs to | Written by | Holds |
|---|---|---|---|
| `app/<app>/agent/<agent>` | this agent, inside this app | the agent's runs in this app | episodes, corrections, procedures for its job in this app |
| `app/<app>/shared` | the application | promotion only (agent proposes, app owner approves) | facts several agents use (facility layouts, payer rules, code relations) |
| `run/<run_id>` | one run | any agent in the run | working state: page map, codes found so far, gaps |

- Recall at runtime: `recall([run, app_agent, app_shared])`; more specific wins on conflict.
- Agents never write to shared memory directly; without that gate one agent's mistake spreads.
- Version upgrades do not wipe memory (it belongs to the app). Each item is tagged with the agent
  version that wrote it, so items can be reviewed after a big change.
- Every item keeps provenance (agent, version, run_ids, pages), confidence, and an expiry/review date.
- No patient identifiers in memory; every candidate passes an identifier check before save. Case
  lookups by claim/document id are database queries, not memory.

### 9.3 Kinds
| Kind | Content | Where |
|---|---|---|
| Working | pages read, open tasks, gaps, checkpoints | `run/` scope + LangGraph state/checkpointer |
| Episodic | past cases and outcomes, corrections | `app/<app>/agent/<agent>` |
| Procedural | learned habits ("re-read handwritten MAR pages at higher resolution") | agent's app memory; proven ones become skills |
| Semantic | domain/facility facts, code mappings | `app/<app>/shared` + reference tables/lookup tools |

### 9.4 Interface
```python
class MemoryStore(Protocol):
    def recall(self, scopes: list[Scope], query: str, k: int = 5, filters: dict | None = None) -> list[Memory]: ...
    def remember(self, scope: Scope, item: Memory) -> str: ...        # agent or run scope only
    def propose(self, item_id: str, to: Scope) -> str: ...            # candidate for app shared
    def promote(self, proposal_id: str, approved_by: str) -> None: ...
```
- Backend: file/SQLite first, then Postgres + pgvector: `namespace`, `kind`, embedding, provenance JSON.
- Code home: `agent_core/memory/` (interface + stores); each agent folder holds only its recall/write policy.
- Retrieval at decision points only, top-k above a threshold; each recall/write logged as `mem`/`memw`
  events with scores and whether used — so the UI can show which memory changed a decision.
- Semantic cache: term → code mappings may be cached, always confirmed by the lookup tool; expire on
  code-set updates.
- Build order: agent memory + run memory first; shared memory and promotion when two agents exist.

---

## 10. Learning loop

### 10.1 Where lessons come from (all inside an application)
1. **Reviewer feedback (strongest):** coder accepts, rejects or edits a finding ("missed J1885
   ketorolac on p.7", "order cancelled, not billable") → memory linked to run, pages and the step that went wrong.
2. **The turns the agent took (no one has to say anything):**
   - detours that paid off — low-confidence page cleared on re-read, follow-up fetch found missing evidence → take that path directly next time;
   - wasted turns — pages fetched and never cited, retries that didn't help → skip next time;
   - disagreements between agents — e.g. Reader typed a page as MAR but the coder found procedure notes.
3. **Outcomes (when available):** appeal won/lost, payer decision — confirm or weaken lessons.

### 10.2 How "turns" are known without model thinking
- Built from **recorded actions**, not chain of thought (Claude only returns summarised thinking, which
  can be hidden and changes between models). The graph records pages read/fetched and order, tool
  calls with inputs/outputs/tokens/time, retries with before/after confidence, whether fetched pages
  were cited, gaps raised and filled. "Detour paid off" vs "wasted turn" is computed by code
  (fetched + cited = useful; fetched + never cited = wasted).
- The model adds **structured explanation on purpose**: output fields like `extraction_rationale`,
  `evidence_pages`, `confidence`.
- **Reflection step after the run:** a separate model call gets the event log, final output and
  reviewer verdict and writes a candidate rule with page evidence. It is a candidate until confirmed
  by reviewer feedback or repeated runs.
- Summarised thinking may be stored for debugging (restricted, hidden by default), never as a lesson source.

### 10.3 From candidate to improvement
1. Signal lands as a candidate in `app/<app>/agent/<agent>`.
2. Confirmations raise confidence; contradictions lower it. Require repeated evidence before learning
   from a single correction. Root-cause class: retrieval, extraction, reasoning, coding, tool.
3. Promotion path A: overlay lesson useful to other agents in the app → `app/<app>/shared` (app owner approves).
4. Promotion path B: Agent Studio looks across apps; when the same lesson appears in several apps for
   one agent, Studio suggests a skill/prompt/graph change → review → run agent golden set **and every
   application's evals** (any regression blocks) → release new agent version → apps upgrade when their evals pass.
5. Rollback and expiry supported. Efficiency lessons may reorder steps, never skip mandatory ones.
   Hard rules the agent can never change (e.g. never infer a diagnosis without evidence).
6. Agent Studio "Train" tab trains skills (agent-wide); Application Studio trains the app's memory.

---

## 11. Versioning
- **One version per agent** (semver) covering code, core graph, skills/prompts, tools, contract.
  (Decision: no app-level versioning of agents — avoids a maintenance nightmare.)
- Applications pin exact versions and choose when to upgrade; every run records versions.
- Agent cards show which applications use which version. Never delete a version in use; deprecate it.
- Run the application's evals before switching versions (manual button in MVP).
- Overlay/app config in Git for MVP; no overlay versioning UI.
- Published agent versions in the DB are immutable (§5.7).

---

## 12. Runs, events and logs

### 12.1 Event schema
```json
{
  "event_id": "evt_...", "run_id": "run_...", "seq": 142,
  "step_id": "mar.04", "parent_step_id": "mar.03",
  "agent": "mar", "agent_version": "1.4.0", "app_id": "appeal", "app_version": "2.1",
  "kind": "pipe|llm|tool|fetch|mem|memw|ev|gap|out",
  "title": "Fetch p.9, p.10",
  "decision_summary": "Following L-008, search only nursing pages.",
  "started_at": "...", "ended_at": "...",
  "tokens_in": 300, "tokens_out": 110,
  "model": "...", "prompt_version": "...", "skill_hash": "...",
  "iteration": 2, "triggered_by": "mar.03",
  "pages": [{ "page": 9, "page_type": "nursing_flowsheet", "role": "read|evidence|empty", "extracted": "...", "ref": "s3://..." }],
  "pages_requested": [9, 10], "pages_returned": [9, 10], "already_read": [],
  "memory": [{ "id": "L-008", "score": 0.93, "used": true, "led_to_pages": [9, 10] }],
  "tool": { "name": "search_document", "args_ref": "s3://...", "result_ref": "s3://...", "status": "ok|error" },
  "data": { "confidence": 0.88, "page_count": 14 },
  "payload_ref": "s3://...", "payload_sha256": "..."
}
```
Built Reader emits: event_id, run_id, seq, step_id, parent_step_id, agent, kind, title,
decision_summary, tokens, iteration, triggered_by, pages[], data (confidence, page_count,
document_id, size_bytes). Cost fields are optional; no dollar values in source data.

### 12.2 Rules
- Every step emits one structured event from agent code (emitter with seq + lock; async/batched in prod).
- Reasoning and memory recorded **per step with page references**; page-level views derived via
  `event_pages(run_id, page, event_id, role)`. Reasoning is at page level, memory use at page level.
- In one tool call an agent may read many pages, or go back and fetch other pages; every follow-up
  records iteration, triggered_by, reason, pages requested/returned, already-read pages skipped.
- Large content (prompts, tool results, page text) to S3 with identifiers removed; event stores pointer + checksum.
- Show **decision summaries**, not hidden model reasoning.
- One trace across agents: `run_id` and session id on every A2A call.
- Checkpoints (resumable state) and events (history) are separate; events also exported as OTel spans.
- Local dev: events written as JSONL at `DATA_DIR/events/<run_id>.jsonl`.

### 12.3 Streaming
SSE (`event: step`, id = seq; final `event: done`), resume with `Last-Event-ID` / `?after=seq`;
client de-duplicates by seq/event_id.

### 12.4 Retention
- Postgres hot store for **30 days** (configurable per data type/client), then export run events and
  checkpoints by monthly partition to **S3 Parquet**, drop from Postgres; query with Athena or
  rehydrate one run on demand. S3 lifecycle to Glacier and deletion per contract/PHI rules.
- Keep permanently in Postgres: registry, versions, graphs, approved lessons, facts/evidence for open
  claims, feedback, evals, run summaries.

---

## 13. API (control plane)

### 13.1 Built (services/api)
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | `{status, agents: {reader: true/false}}` |
| GET | `/agents` · `/agents/{id}` | Agent card + stats (runs, completed, failed, running, pages, tokens) + recent runs |
| POST | `/documents` | Multipart upload → `local://uploads/<upl_id>/<name>` |
| POST | `/documents/sample` | Copy sample REC-2291.pdf as an upload |
| GET | `/documents/{doc}/pages/{n}` | Latest page markdown (`.v*.md`) |
| POST | `/agents/{id}/sessions` | Open playground session |
| POST | `/agents/{id}/runs` | 202; saves `runs/<run_id>.json`; background thread calls agent A2A with `metadata.run_id` |
| GET | `/runs` · `/runs/{id}` | List; detail with events and output |
| GET | `/runs/{id}/events` | SSE stream |
IDs validated `[a-z]+_[a-z0-9]{6,32}`. CORS default `http://localhost:5173`.

### 13.2 Planned
`POST /agents/register`, `DELETE /agents/{id}/sessions/{sid}`, `GET /agents/{id}/graph[?overlay=app]`,
`GET /agents/{id}/memories?scope=`, `GET /agents/{id}/candidates`, `POST /agents/{id}/promote`,
`GET /tools`, `POST /tools/register`, `POST /tools/{name}/test`, `/applications[/{id}]`,
`POST /applications/{id}/runs`, `POST /applications/{id}/evals`, `GET /runs/{id}/pages/{n}`,
`POST /runs/{id}/cancel`, `POST /feedback`, `GET /lessons?status=`, `POST /lessons/{id}/approve|reject`,
documents via pre-signed S3 URL. All authorised per tenant and role.

---

## 14. Data model (Postgres)

| Table | Key columns |
|---|---|
| `agents` | id, slug, name, kind (generic/pipeline), category, owner, status |
| `agent_versions` | agent_id, version, model, skill_ref, tools[], output_schema, limits, contract, runtime_arn, alias, status (draft/live/deprecated), eval_score, published_at |
| `skills` | id, version, text, hash |
| `tools` | id/name, source, schema, endpoint, status, version |
| `agent_tool_grants` | agent_version_id, tool_name |
| `kg_nodes` / `kg_edges` | graph_id, node_id, kind, condition, mandatory · from, to |
| `applications` | id, name, status, version, config jsonb |
| `app_agents` | app_id, agent_id, pinned_version |
| `overlays` | app_id, agent_id, graph jsonb |
| `documents` / `pages` | s3_uri, mime, page_count, checksum · page, page_type, author_role, confidence, markdown_ref, markdown_version |
| `runs` | id, app_id, app_version, document_id, pinned_versions, status, recommendation, tokens, started/ended |
| `run_events` | §12.1, partitioned by month |
| `event_pages` | run_id, page, event_id, role |
| `memories` | id, namespace (`app/<app>/agent/<agent>` · `app/<app>/shared` · `run/<id>`), kind, text, embedding, provenance, agent_version, confidence, status, uses, expires_at |
| `lessons` / `promotions` | source (feedback/trace/outcome/reflection), root_cause, eval_result, status · lesson_id, as (shared/skill/graph), from/to version, checks |
| `feedback` | run_id, step_id/fact_id, correction, reason, reviewer |
| `eval_sets` / `eval_runs` | dataset, scope · metrics, passed |
| `sessions` | id, agent_id, alias, started_at, ended_at |

Registration: agents register into the Postgres `agents` table (from deploy pipeline or Register page).

---

## 15. User interface

**Design language:** paper background `#EEF0EA` with dot grid; Instrument Serif headings; Inter body;
JetBrains Mono for ids; green `#0F766E` and blue `#0369A1` accents; amber for warnings; editorial
card style. Rejected: "matrix" falling-text background. Top bar: **Agent Studio | Application
Studio**, status pill ("Reader live" when API reaches the agent, else "Sample data").

### 15.1 Agent Studio (`/agents`)
- Agents | Tools switch; Register agent; access to graph studio and tools registry.
- **Agent card** (editorial; chosen from options 1 and 5; value mode as split card, not a toggle):
  category, version, live pill ("3 running" / Idle / Draft / Offline), "Live agent" pill for real
  agents, name, A2A handle, "N to review" next to handle; split **Quality** (eval ring vs gate,
  trend) | **Found · 30 days** — the value is **codes found** (Diagnosis/MAR) or pages read (Reader),
  **not dollars** (no cost data; "not billed" removed); usage row: runs, tokens, token cost (or —);
  footer: apps using it, **Connect** (opens a new session and playground).
- **Running border:** animated sweep while runs in progress, speed reflects load, amber when a
  dependent tool is degraded, static when idle, off with reduced motion. Equal card heights.
- Card used by several applications: footer shows count; drawer lists each app's pinned version,
  eval and upgrade status; app evals and memory never summed.
- **Detail drawer** (620 px): Overview (incl. live recent runs), Run (connect + curl; run from
  details), Train, Graph (knowledge graph), Contract, Memory (scope switcher), Evals, Versions.

### 15.2 Playground (`/agents/:id/playground`)
- Opens from card Connect or drawer; chat interface that greets with what the agent expects
  (contract inputs, required/optional), sample chip, attach PDF/TIFF/PNG/JPEG, or type a `document_id`.
- Confirms before running; streams steps live (progress pages x/N, event list with kind and tokens);
  on finish: page table (page, type, author, confidence, reads), click page → extracted text; "Open
  run"; "Save as eval case" (planned).
- Right rail: contract inputs checklist, pages read, tokens, events, page text; session id and start
  time; New chat; End session. Offline banner with how to start services.
- Playground runs labelled and excluded from production counts.

### 15.3 Graph canvas (`/agents/:id/graph`)
React Flow; steps left to right, branches below with conditions; mandatory nodes solid green; overlay
nodes dashed "+ app"; toggle Core only | + overlay.

### 15.4 Tools registry (`/tools`)
Table: tool, source, used by, calls 7d, p50, errors, status; drawer with schema, allowed agents,
endpoint, test call, manage access. Tools (S3 get, MCP tools) are generalised outside agents; tool
token use is recorded on the calling step.

### 15.5 Register agent (`/agents/register`)
Steps: Source (runtime ARN / manifest / pipeline → fetch agent card) · Identity · Contract (inputs
can include files: PDF/TIFF by reference; compatibility check) · Tool access (incl. S3-backed get,
MCP) · Memory · Knowledge graph · Evals and gate. Registers as Draft; live after first passing eval.

### 15.6 Application Studio (`/apps/:id`)
App list (Live / Draft / Idea). Tabs: **Pipeline** (claim → Reader → parallel agents → Reconcile →
recommendation; pinned versions; step details: version selector, mapping, overlay, memory count) ·
**Evals** (recommendation accuracy, evidence per billed code, missed-code recall, p50, tokens per
claim, failure attribution by agent, memory on vs off) · **Runs** · **Settings** · Train (improve
procedural skill from app feedback).

### 15.7 Run views (`/runs/:id`)
Header: claim/file, status/recommendation, duration, steps, tokens, pages read (x of N), memory reads/writes.
- **Agents (circle tab):** orbs per agent (Rd/Dx/Sv/Ma/Rc) showing steps, pages traversed,
  follow-ups; click to see inside. Reader shows page grid (type, confidence, "re-read" marks); others
  show a draggable React Flow graph with follow-up fetches as dashed edges labelled with pages and reason.
- **Full flow:** all agents as swimlanes in one draggable map (single-agent runs wrap into rows of 7);
  page strips (first pass vs follow-up); filter chips by kind; step panel (ids, parent, tokens,
  decision summary, pages touched and extracted, tool args/result, memories with scores, flag step,
  copy raw event).
- **Timeline** view of steps over time.
- **Movie:** one step at a time with previous/next cards, play/pause, slider, 0.5×/1×/2×, agent
  chapters, ←/→ keys; full-screen experience.
- Live runs refetch every second while running; built from the saved event log.
- Planned page view: every step from every agent that touched a page.

### 15.8 Designed, not yet built in React
Investigation workspace (page index, highlighted markdown + original page toggle, findings, live
reasoning timeline, working memory, gaps with "Add correction"); Learning Centre (correction → root
cause → candidate → evaluation → approval; memory impact charts: "Learning" and "Impact" artboards).

### 15.9 Accessibility
Real buttons/links, labelled controls, Escape closes, ←/→ steps, aria-live for chat and movie,
reduced motion, contrast ≥ 4.5:1.

---

## 16. Repository and build (current state)

### 16.1 Monorepo (chosen over separate repos)
```
medical-record-intelligence/
├── pyproject.toml            uv workspace root; uv.lock; .python-version (3.12)
├── packages/platform-core/   config, llm (LiteLLM + mock), events, storage
├── agents/reader/            agent.yaml, Dockerfile (port 9000), src/reader/, tests/ (17 pass)
├── services/api/             platform_api/main.py, tests/ (4 pass)
├── web/                      React app, Vite proxy /api → :8000
├── applications/appeal_review/   (next)
├── data/samples/             synthetic REC-2291 (14 pages) PDF + TIFF (scripts/make_sample_record.py)
├── scripts/dev.sh  docs/SPEC.md  Makefile  .env.example
```
Each agent keeps its own pyproject, version, tests and Dockerfile, so it can move to its own repo later.

- `platform_core`: `Settings` from env; `LLMResult` (tolerant `.json()`), `VisionRequest`,
  `LiteLLMClient` (api_base, api_key, response_format), `MockLLMClient`, `make_client`; `RunEvent`,
  `PageRef`, `Emitter`, `JsonlSink`, `MemorySink`; `LocalStore` with path-escape check.
- Reader files: taxonomy, schemas (ReaderInput, FileRef, Section, Medication, Entities, PageResult,
  PageSummary, ReaderOutput), prompts, files (sniff, inspect, render), extract, page_map, mock_model,
  graph (`run_reader`), server, cli.
- Web: `src/api/live.ts` (live client, `eventsToRun` adapter, `isLiveRun`), `ReaderPlayground.tsx`,
  client merges live Reader stats into the card; other agents/apps still sample data.

### 16.2 Python with uv
- One workspace, one `.venv`, one `uv.lock`; members `packages/platform-core`, `agents/reader`,
  `services/api`; `[tool.uv.sources] platform-core = { workspace = true }`; dev group pytest, httpx.
- Makefile: `setup` (uv sync + npm install), `sync`, `lock`, `sample`, `dev`, `test`, `reader-test`,
  `api-test`, `reader-run`, `reader-serve`, `api-serve`, `web`, `clean-venv`.
- `scripts/dev.sh`: checks uv, `uv sync`, makes sample if missing, starts Reader, API, Vite; absolute shared `DATA_DIR`.
- Reader Dockerfile: `uv sync --frozen --no-dev --package reader-agent --extra litellm`.

### 16.3 Environment variables (`.env`)
```bash
LLM_MODE=mock                          # mock | litellm
LLM_BASE_URL=http://localhost:4000     # LiteLLM proxy
LLM_API_KEY=
VISION_MODEL=                          # page-reading model name in LiteLLM
SMALL_MODEL=
LLM_TIMEOUT_S=120
MOCK_LATENCY_S=0.4                     # mock only
DATA_DIR=.data                         # shared by agent and API
READER_URL=http://localhost:9000
CORS_ORIGINS=http://localhost:5173
```
Do not set `PORT` in `.env` (Reader and API both read it; defaults 9000/8000). Rarely needed:
`SAMPLES_DIR`, `AGENTCORE_RUNTIME_URL`.
The user's `agent_test` repo adds: `OKTA_TOKEN_URL`, `OKTA_CLIENT_ID`, `OKTA_CLIENT_SECRET`,
`OKTA_SCOPE`, `LITELLM_BASEURL`, `LITELLM_MODEL`, `LITELLM_MAX_TOKENS`, `LITELLM_THINKING_MODE`,
`LITELLM_THINKING_BUDGET`, `LITELLM_THINKING_DISPLAY`, `LITELLM_EFFORT`, `LITELLM_STREAM`,
`LITELLM_INPUT_PRICE_PER_MTOK`, `LITELLM_OUTPUT_PRICE_PER_MTOK`.

### 16.4 Verified end to end
Upload sample (PDF and TIFF) in browser → run → 19 step events streamed + done → 14 pages, page 12
re-read (0.71 → 0.88) → page table and page text → run opens in Agents, Full flow and Movie views;
no browser errors; agent stats update on the card.

---

## 17. Review of the user's `agent_test` repo (coder agent)

Current: uv project; `agents/coder_agent/` (`__main__.py`, `agent.py` CoderAgent = skill + model +
graph, `graph.py`, `config.toml` overrides, `skills/coder_agent.prompt`, `tools/`, `memory/`,
`samples/`, `data/`); `agents/common/` (`config.py`, `runner.py` shared CLI loop, `events.py`
streamed/full events, `auth/auth.py` Okta, `model/litellm_chat.py` with reasoning capture, `skills/`
Skill + SkillProvider + FileSkillProvider, `agent_config/` AgentConfigProvider +
FileAgentConfigProvider, `logger/` run_log.py + usage.py); root tests; `run_logs/`; `src/agent_test/`.

Strengths: shared core, per-agent folders with config and skills, provider interfaces (ready for DB),
run logging, structured page-cited output.

Recommended changes:
1. Move `agents/common/` to its own package (`packages/agent-core`) in a uv workspace.
2. Remove the second root (`src/agent_test/`) or move everything under `src/`.
3. Move root test files into `tests/` (unit vs integration; mark LiteLLM/Okta tests to need credentials).
4. Keep patient data out of the source tree: `DATA_DIR` outside the repo; synthetic samples only.
5. Naming: `common/skills` → `skill_provider.py`; `auth/auth.py` → `auth/okta.py`; avoid two `tools/`.
6. Run logs as JSONL events (§12.1) instead of `.txt`, still printable.
7. Add `server.py` per agent (A2A `message/send`, `/ping`) next to the CLI.
8. Small: README code fence language (clears 2 warnings), hide `__pycache__`, drop empty folders.
9. Generalise `coder_agent` into `GenericAgent` in core so new agents are YAML + prompt + schema (§5.6).
10. Coder agent should take the Reader's page markdown/page map as input instead of one `medical_note.md`.

---

## 18. Open decisions

| Decision | Options / notes |
|---|---|
| Models | LiteLLM base URL and model names to be added by the user; Bedrock/Claude for production |
| One runtime for generic agents vs one per agent | Simpler/cheaper vs isolation/separate scaling |
| Agent definitions: DB vs Git as source of truth | Suggested DB + YAML export |
| Outcome data | Do appeal results come back? Needed for outcome lessons |
| Retention periods | Per client / PHI policy; 30-day hot default |
| Extended thinking | Store or not, who can see; default off |
| Region and PHI eligibility | Verify AgentCore services before real PHI |
| Shared-memory approver | App owner by default; policy for automatic approval |

---

## 19. Non-functional requirements
- Durable checkpoints; idempotent retries; no lost or duplicated final findings.
- Tenant isolation (row-level security), KMS, least privilege, audit of evidence reads.
- Event emission never blocks a run.
- Budgets per run (tokens, time, turns, page fetches) with explicit gaps on exhaustion.
- p50 per claim ≤ 15 min; run page first paint < 2 s with ≤ 500 events.
- Validate healthcare/privacy obligations before real PHI; no compliance certification implied.

---

## 20. Delivery plan

| Slice | Scope | Status |
|---|---|---|
| 1 | Platform core, Reader (vision, mock), API, Agent Studio + playground + run views wired | **Done** |
| 2 | Generic agent runtime; MAR/Coder, Diagnosis, Service, Summary as config; tools (get_page, search_page_map, lookups, validate_evidence) | Next |
| 3 | Memory store (agent + run scopes), mem/memw events, reflection step | |
| 4 | Application Studio with Reconcile, app-shared memory + promotion, evals and gates | |
| 5 | Agents as DB entries, Register page live, Train tab (skill suggestions across apps) | |
| 6 | Postgres + pgvector, S3, AgentCore deployment, observability, retention jobs | |

---

## 21. Acceptance criteria (MVP)
1. Every page of an uploaded PDF/TIFF has a recorded extraction outcome; low-confidence pages flagged and re-read once.
2. Each agent runs standalone from the playground with its contract inputs, in a session, and leaves no memory behind.
3. The same agent runs in two applications with separate memories and overlays, without code changes.
4. Every finalised fact has evidence that passes `validate_evidence`; highlights render on page markdown.
5. A run replays from its event log in Agents, Full flow, Timeline and Movie views; pages read and follow-ups visible per agent.
6. A reviewer correction creates a candidate lesson that cannot affect other agents or apps until approved; shared memory is promotion-only.
7. A skill change that regresses any application's evals is blocked.
8. Apps keep working on pinned versions when a new agent version is released; app memory survives upgrades.
9. Memory on vs off is measurable on the same held-out claims (accuracy, steps, follow-up fetches, tokens).
10. Browser reconnect replays missed events with no duplicates.

### Metrics
Recommendation accuracy, evidence per billed code, missed-code recall, extraction precision/recall,
evidence accuracy, steps and follow-up fetches per claim, tokens per claim, p50 duration, correction
rate, error recurrence. Set numeric targets on a reviewed dataset before production.
