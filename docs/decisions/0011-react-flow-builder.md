# 0011 React Flow builder

Status: Accepted · 2026-12-14

## Decision
The Build tab uses `@xyflow/react` over the agent definition, which stays the source of truth (JSON view alongside).
Layout is automatic (ELK). Settings live in an inspector panel. Locked steps are drawn but not removable. The same
component, read-only, draws runs in the run inspector.

## Consequences
- No hand-positioned graphs to store; the canvas is derived.
- A free-form flow canvas for composing agents is phase 2 and reuses this component.
