---
type: project
title: "Galaxy Field Guides"
tags:
  - project
  - galaxy/agents
status: draft
created: 2026-12-23
revised: 2026-12-30
revision: 8
ai_generated: true
summary: "Agent-powered tutorials and how-tos for Galaxy, on an Astro site developed independently and designed to move into galaxy-hub."
---

# Galaxy Field Guides

Agent-powered tutorials and how-tos for Galaxy. Agents draft, test, review and maintain the content through documented skills, and a human maintainer answers for every page. The site is an independent Astro project that follows galaxy-hub's stack, styling and content conventions so that it can move into the hub later.

Implementation started on 2026-12-26. [`STATUS.md`](STATUS.md) says where it stands and lists the open questions.

## Files

- [`STATUS.md`](STATUS.md) — the running summary of the implementation, each tutorial, and open questions ranked by usefulness.
- [`FINDINGS_TRIAGE.md`](FINDINGS_TRIAGE.md) — each Galaxy problem the guides found, and how far its issue or branch has come.
- [`DESIGN_GOALS.md`](DESIGN_GOALS.md) — 39 design goals, the open questions, and the upstream sources they were checked against.
- [`INITIAL_GUIDES.md`](INITIAL_GUIDES.md) — the first three guides, how the topics were chosen, and what every guide must have.
- [`GOAL_CANDIDATES.md`](GOAL_CANDIDATES.md) — why goals 31 to 39 were proposed, and the changes to existing goals that were settled on 2026-12-30.
- [`EVALS_PLAN.md`](EVALS_PLAN.md) — how to test guides, reviewers and readers, and how the project works with gxui.
- [`RESEARCH_AGENT_WRITTEN_MANUALS.md`](RESEARCH_AGENT_WRITTEN_MANUALS.md) — what others have tried, what studies found, and eight suggestions.
- `reviews/` — independent design reviews by [Codex](reviews/codex.md) and [Fable](reviews/fable.md).
- `blockers/` — Galaxy bugs the guides depend on: [blank rows](blockers/workbook_blank_rows.md) and [numeric names](blockers/workbook_numeric_names.md) in workbook import. Also [memory use on wide sheets](blockers/workbook_wide_sheets.md), which blocks nothing.
- `guides/` — sources and a tutorial outline for [workbook import](guides/workbook-import/OUTLINE.md), [sample sheet RNA-seq](guides/sample-sheet-rnaseq/OUTLINE.md) and [notebook to workflow](guides/notebook-to-workflow/OUTLINE.md).
