# 0018 One workspace with full-height object pages

Status: Accepted · 2026-12-15

## Context
The UI built through slice 8 follows [0014](0014-ui-direction.md). In use, the layout costs more than it gives:

- Every list page stacks the studio switch, a large serif title that repeats it, a second segment switch and a
  "latest run" card before any content. On Applications the workflow canvas starts about 650px down.
- The "latest run" card shows the same run on both studios, playground runs included.
- An agent has its own page (`/agents/:name`); an application is a list-and-detail view under `?app=`, built
  under that card. Both are a versioned definition with a canvas, a contract, memory, evals and runs, yet they
  look and behave differently.
- The builder and run canvases are dark blocks on a light page, with steps in a narrow column and much empty space.
- With nothing selected, the builder's inspector shows the whole agent's settings as one long form.
- In the run inspector the event detail sits below a tall canvas, so reading an event means scrolling.
- Workflow runs and their child runs are not grouped in the runs list.

A clickable mockup of the change was reviewed on 15 December 2026.

## Decision
The visual language of 0014 stays: fonts, paper, accent, event-kind palette, motion. The layout changes:

| Area | Before | After |
|---|---|---|
| Shell | Top bar with an Agent Studio · Application Studio switch; a segment switch per studio | A left menu grouped **Build** (Agents, Tools), **Ship** (Applications), **Observe** (Runs), with counts; **Jump to** (⌘K) at its top. Collapsed to icons by default; a button expands or collapses it anywhere, and the choice is remembered |
| List pages | Large serif studio title, then a "latest run" card | A small eyebrow and serif page title; **activity tiles** scoped to the page (running now, needs attention, to review) |
| Agents list | Cards for every agent | Cards for published agents; drafts as short rows under them |
| Applications | List and detail under `?app=` | A table of applications; each opens its own page, `/applications/:name` |
| Agent and application pages | Different layouts | One **object page**: sticky header (name, version, draft state, primary action, a `⋯` menu for copy, rename, delete), tabs, and Build filling the viewport height |
| Canvases | Dark | Light, on the page's paper and dot grid |
| Builder inspector | Agent settings when nothing is selected | Settings of the selected step; links to whole-agent (or whole-application) settings at its foot |
| Builder problems | Text beside Publish, marks on nodes | Also a **problems bar** under the canvas; each problem selects its node. Applications also list changes against the live version there |
| Run inspector | Canvas, then detail below | Canvas and detail side by side; a compact timeline under them in the Steps view |
| Runs list | Flat | Workflow runs expand to their child runs; status chips with counts; relative times; grouped by day |

The agent drawer stays as the quick look from a card. No API change: every screen uses what the API returns today.

## Consequences
- [10-ui.md](../10-ui.md) is rewritten for the shell, list pages, object page, builder, run inspector and runs list.
- Slice 9 of the [roadmap](../roadmap.md) builds it; images and the reference application move to slices 10 and 11.
- Shared parts appear (object page header, problems bar, activity tiles), and the canvas theme becomes light.
- Things the mockup showed that need data the API does not return wait: a runs sparkline per agent and runs in
  30 days per application.

## Replaces
0014's shell (the studio switch and segment switches) and its screen layouts. Its visual language stands.
