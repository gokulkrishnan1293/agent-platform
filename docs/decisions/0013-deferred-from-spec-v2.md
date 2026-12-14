# 0013 Deferred or dropped from SPEC_v2

Status: Accepted · 2026-12-14 · Row "Flows, Reconcile, merge node, Application Studio pipeline" superseded by [0016](0016-application-workflows.md)

| SPEC_v2 item | Now | Why |
|---|---|---|
| A2A server per agent, AgentCore runtime | Deferred | Agents run in the worker; a serving boundary can be added later without changing definitions. |
| Overlays on an agent's graph per application | Dropped for phase 1 | Applications pin versions; variation is a new agent version or skill. |
| "Knowledge graph" as the agent's investigation graph | Renamed | The agent's steps are its graph. "Knowledge graph" is reserved for domain knowledge, delivered by tools. |
| App-shared memory and promotion across agents | Deferred | Needs flows; one agent's error must not spread. |
| Learning across applications ("Train" tab suggesting skill changes) | Deferred | Depends on several applications existing. |
| Reflection step | Deferred, off by default | Promotion by code first; measure before adding model cost. |
| Bounding boxes, dollar value on cards | Dropped | As in SPEC_v2. Token cost is shown; claim value is not. |
| Flows, Reconcile, merge node, Application Studio pipeline | Phase 2 | Phase 1 applications run single agents. |
| Register-agent wizard (ARN, manifest) | Dropped | Agents are created in the UI; nothing external to register. Its layout is reused for New agent ([0014](0014-ui-direction.md)). |
| Movie view, orbs | Movie: kept as the inspector's Replay layout ([0014](0014-ui-direction.md)). Orbs: deferred | Replay reads the saved event log; orbs need multi-agent flows. |
