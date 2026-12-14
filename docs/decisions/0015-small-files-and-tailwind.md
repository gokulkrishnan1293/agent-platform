# 0015 Small, grouped files; Tailwind for the UI

Status: Accepted · 2026-12-14

## Context
The framework is meant to grow for a long time, with tools, steps, screens and applications added by different
people. Large files and catch-all modules are what make that kind of codebase hard to change. The UI also needs one
styling approach that carries the demo's visual language (0014) without a separate stylesheet per screen.

## Decision
- No file has more than 100 lines of code unless that can't be avoided. Every exception is listed, with a reason,
  in `.file-size-allow`, and CI enforces both the limit and the listed sizes.
- Code is grouped by area, with one thing per file and one public surface per folder. There are no grab-bag
  modules.
- The web app uses React, Tailwind CSS and React Flow. The design tokens are Tailwind theme variables defined
  once; components use utilities only.

Details are in [13-code-conventions.md](../13-code-conventions.md).

## Consequences
- More files and more imports. In return, every file can be read in one sitting and its folder says what it is.
- The size check is part of slice 0, so it holds from the first line of code.
