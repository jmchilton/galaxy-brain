---
type: project
title: "Galaxy Field Guides"
tags:
  - project
  - galaxy/agents
status: draft
created: 2026-12-23
revised: 2026-12-23
revision: 4
ai_generated: true
summary: "Agent-powered tutorials and how-tos for Galaxy, on an Astro site developed independently and designed to move into galaxy-hub."
---

# Galaxy Field Guides

Agent-powered tutorials and how-tos for Galaxy. Agents draft, test, review and maintain the content through documented skills, and a human maintainer answers for every page. The site is an independent Astro project that follows galaxy-hub's stack, styling and content conventions so that it can move into the hub later.

There is no implementation plan yet. Three initial guides have been outlined.

## Files

- [`DESIGN_GOALS.md`](DESIGN_GOALS.md) — 30 design goals, the open questions, and the upstream sources they were checked against.
- [`INITIAL_GUIDES.md`](INITIAL_GUIDES.md) — the first three guides, how the topics were chosen, and what every guide must have.
- `blockers/` — Galaxy bugs the guides depend on: [blank rows](blockers/workbook_blank_rows.md) and [numeric names](blockers/workbook_numeric_names.md) in workbook import. Also [memory use on wide sheets](blockers/workbook_wide_sheets.md), which blocks nothing.
- `guides/` — sources and a tutorial outline for [workbook import](guides/workbook-import/OUTLINE.md), [sample sheet RNA-seq](guides/sample-sheet-rnaseq/OUTLINE.md) and [notebook to workflow](guides/notebook-to-workflow/OUTLINE.md).
