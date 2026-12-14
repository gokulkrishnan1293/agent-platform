# Open questions

Each question has the default we build with until it is answered. When one is answered, move the answer into the
relevant doc (and a decision record if it is a design choice) and delete it here.

| # | Question | Default until answered | Affects |
|---|---|---|---|
| 1 | Which LiteLLM proxy do developers use: the company proxy (Okta auth), or a local proxy in Docker Compose that is allowed by policy? | The company proxy with Okta client credentials; `LLM_MODE=fake` for offline work and tests. | 0003, setup |
| 2 | Which embedding model, and when? | Deferred; recall uses filters + full-text search. | Memory |
| 3 | Reflection: should a model call after runs propose candidate lessons? | Off; promotion by code only. | Memory |
| 4 | Do lessons need approval, or auto-activate after N cases? Who approves? | Candidate after 3 distinct cases; an editor approves. `auto_activate` per agent. | Memory |
| 5 | Branches in agent steps? | Not in phase 1. Loops only inside agent steps and via `for_each`. | Agents, builder |
| 6 | Composing agents into flows inside an application: phase 1 or 2? | Phase 2. Phase 1 applications pin agents and own memory only. | Applications |
| 7 | Authentication and roles. | Local bearer tokens; roles admin/editor/viewer; consuming systems get an application-scoped token. | API, UI |
| 8 | Multi-tenancy. | Single tenant. No `tenant_id` columns yet. | Data model |
| 9 | Visual style: CLAIRE console (Inter, indigo) or SPEC_v2 editorial (serif, paper)? | CLAIRE console style. | UI |
| 10 | Retention of runs, events and blobs. | Keep everything in phase 1; at least the longest feedback window. | Runs |
| 11 | Agent version numbering: semver proposed by the UI, or plain integers like skills? | Semver; major on breaking contract change. | Agents |
| 12 | A second, later outcome signal (e.g. appeal won or lost weeks after the coder's answer)? | Not modelled; feedback revisions can carry it later if needed. | Memory, feedback |
| 13 | Where does the reference application's synthetic eval set (~30 cases) come from? | We generate synthetic records and gold answers, reviewed by a senior coder. | Slice 8 |
