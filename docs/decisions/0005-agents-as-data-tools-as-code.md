# 0005 Agents and skills are data; tools are code

Status: Accepted · 2026-12-14

## Decision
Agent definitions and skill versions are rows in Postgres, edited in the UI, immutable once published. Tools are Python
functions with pydantic input/output, registered with `@tool(name, version)` and synced to a `tools` table on startup.
The same tool can be a tool step or a tool offered to an agent step.

## Consequences
- Adding a capability = write a tool, deploy, then use it in the UI.
- Runs record agent version, exact tool versions and skill sha256, so any output is reproducible.
- DB is the source of truth for agents and skills; a YAML export for review is a possible later addition.
