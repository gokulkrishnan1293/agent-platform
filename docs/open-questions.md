# Open questions

Each question has the default we build with until it is answered. When one is answered, move the answer into the
relevant doc (and a decision record if it is a design choice) and delete it here. Numbers are not reused.

| # | Question | Default until answered | Affects |
|---|---|---|---|
| 2 | Which embedding model, and when? | Deferred; recall uses filters + full-text search. | Memory |
| 3 | Reflection: should a model call after runs propose candidate lessons? | Off; promotion by code only. | Memory |
| 4 | Do lessons need approval, or auto-activate after N cases? Who approves? | Candidate after 3 distinct cases; approved in the UI. `auto_activate` per agent. | Memory |
| 5 | Branches in agent steps? | Not in phase 1. Loops only inside agent steps and via `for_each`. | Agents, builder |
| 6 | Composing agents into flows inside an application: phase 1 or 2? | Phase 2. Phase 1 applications pin agents and own memory only. | Applications |
| 7 | Okta details for the UI (application/client id, issuer), and how the auth layer in front of the API passes on the user's identity (header or claim). Roles? | UI has no sign-in; API acts as the seeded user `local`; no roles. Auth stays outside the platform ([12-api.md](12-api.md#auth)). | API, UI |
| 8 | Multi-tenancy. | Single tenant. No `tenant_id` columns yet. | Data model |
| 9 | Visual style: the agent-platform demo (Instrument Serif headings, Inter, JetBrains Mono, teal-green accent, dotted paper background), the CLAIRE console (Inter, indigo), or a company design system? | The agent-platform demo's style ([0014](decisions/0014-ui-direction.md)). | UI |
| 10 | Retention of runs, events and blobs. | Keep everything in phase 1; at least the longest feedback window. | Runs |
| 11 | Agent version numbering: semver proposed by the UI, or plain integers like skills? | Semver; major on breaking contract change. | Agents |
| 12 | A second, later outcome signal (e.g. appeal won or lost weeks after the coder's answer)? | Not modelled; feedback revisions can carry it later if needed. | Memory, feedback |
| 13 | Where does the reference application's synthetic eval set (~30 cases) come from? Who reviews it? | We generate synthetic records and gold answers, reviewed by a senior coder. | Slice 8 |
| 14 | CPT codes for the service agent: CPT is licensed by the AMA. Does the company hold a licence we may use? | Public code sets only (ICD-10-CM, HCPCS Level II, NDC); services use HCPCS and clearly fake placeholder codes. | Slice 8 |
| 15 | Which proxy model runs the reference agents, and the LiteLLM proxy and Okta values? | Fake mode; parts 1 and 2 of slice 8 only ([roadmap](roadmap.md#slice-8-plan)). | Slice 8, models |
