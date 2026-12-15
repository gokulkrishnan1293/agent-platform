# Open questions

Each question has the default we build with until it is answered. When one is answered, move the answer into the
relevant doc (and a decision record if it is a design choice) and delete it here. Numbers are not reused.

| # | Question | Default until answered | Affects |
|---|---|---|---|
| 2 | Which embedding model, and when? | Deferred; recall uses filters + full-text search. | Memory |
| 3 | Reflection: should a model call after runs propose candidate lessons? | Off; promotion by code only. | Memory |
| 4 | Do lessons need approval, or auto-activate after N cases? Who approves? | Candidate after 3 distinct cases; approved in the UI. `auto_activate` per agent. | Memory |
| 5 | Conditional branches (a step that runs only when a condition holds), in agents or workflows? | Not in phase 1. Every step runs; loops only inside agent steps and via `for_each`. Workflows have parallel steps, not conditional ones. | Agents, applications, builder |
| 7 | Okta details for the UI (application/client id, issuer), and how the auth layer in front of the API passes on the user's identity (header or claim). Roles? | UI has no sign-in; API acts as the seeded user `local`; no roles. Auth stays outside the platform ([12-api.md](12-api.md#auth)). | API, UI |
| 8 | Multi-tenancy. | Single tenant. No `tenant_id` columns yet. | Data model |
| 9 | Visual style: the agent-platform demo (Instrument Serif headings, Inter, JetBrains Mono, teal-green accent, dotted paper background), the CLAIRE console (Inter, indigo), or a company design system? | The agent-platform demo's style ([0014](decisions/0014-ui-direction.md)). | UI |
| 10 | Retention of runs, events and blobs. | Keep everything in phase 1; at least the longest feedback window. | Runs |
| 11 | Agent version numbering: semver proposed by the UI, or plain integers like skills? | Semver; major on breaking contract change. | Agents |
| 12 | A second, later outcome signal (e.g. appeal won or lost weeks after the coder's answer)? | Not modelled; feedback revisions can carry it later if needed. | Memory, feedback |
| 13 | Where does the reference application's synthetic eval set (~30 cases) come from? Who reviews it? | We generate synthetic records and gold answers, reviewed by a senior coder. | Slice 12 |
| 14 | CPT codes for the service agent: CPT is licensed by the AMA. Does the company hold a licence we may use? | Public code sets only (ICD-10-CM, HCPCS Level II, NDC); services use HCPCS and clearly fake placeholder codes. | Slice 12 |
| 16 | Application eval sets, and a publish gate for application versions? | None: publishing an application version is ungated (`ungated: true`); each agent has passed its own gate. | Applications, evals |
| 17 | Should one agent be usable by several steps of one workflow (for example a reader run twice on different inputs)? | No: each agent is used by at most one agent step, so feedback finds one run per case. | Applications, feedback |
| 18 | Should an application's draft be runnable (a playground for workflows), before it is published? | No: **Run** runs the live version only. To try a change, publish it and make the earlier version live again if it is worse; each agent in it can be tried in its own playground. | Applications, UI |
| 15 | Which proxy model runs the reference agents, and the LiteLLM proxy and Okta values? | Fake mode; parts 1 and 2 of slice 12 only ([roadmap](roadmap.md#slice-12-plan)). Slice 10's proxy check waits for it too, and should also find out whether the proxy serves GPT reasoning models through OpenAI's Responses API (needed for their reasoning text) and how its `drop_params` is set ([roadmap](roadmap.md#slice-10-plan)). | Slices 10 and 12, models |
| 19 | Should publishing check that every agent step that may see images uses a model that accepts them? The proxy's `GET /v1/models` doesn't say; LiteLLM's `/model/info` may (`supports_vision`). | No check: a model that refuses images fails the call with the proxy's message. | Agents, models |
| 20 | Should an agent step be able to keep an image in its inputs from the model (pass it only to tools)? | No: every image in an agent step's inputs is shown; a step that shouldn't see one leaves it out of its inputs. | Agents |
| 21 | Should save or publish check that a model supports reasoning, and which settings it refuses with it? The proxy's `GET /v1/models` doesn't say; LiteLLM's `/model/info` may (`supports_reasoning`). | No check beyond the warnings on save ([03-agents.md](03-agents.md#reasoning)): a model that refuses fails the call with the proxy's message. | Agents, models |
| 22 | Should consuming systems get deltas pushed (webhook, a dedicated stream endpoint), or a validated partial output while a run is running? | No: they read the run's SSE stream, whose deltas are provisional and unvalidated; the validated output arrives once, when the run finishes. | Runs, applications |
