---
upstream_base_branch: release_26.2
parent_branch: workbook_blank_rows_26_2
---
# workbook_wide_sheets_26_2

- [Open PR](https://github.com/jmchilton/galaxy/compare/workbook_blank_rows_26_2...jmchilton:galaxy:workbook_wide_sheets_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2)

## Status

Status: `branches_implemented_needs_ci`. READY; hardened once. Head `0323d8b6f29`, three commits on `workbook_blank_rows_26_2` at `d19f6b3acf9`. Worktree: `~/projects/worktrees/galaxy/branch/workbook_wide_sheets_26_2`.

No PR, and none to be opened without John's say.

CI not yet seen.

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Normal review](subagents/normal_review.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md)

## Context

Makes workbook parsing memory follow the filled cells in mapped columns instead of rows times sheet width. Plan: [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md). John decided this is an ordinary memory bug worked on in public; that decision covers this bug only.

Branched from `workbook_blank_rows_26_2` at `d19f6b3acf9`, which rewrote the readers this changes.

## Decisions

- John decided this is an ordinary memory bug, worked on in public. No GitHub issue.
- Merges cleanly with `workbook_numeric_cells_26_2` at `09f871346b2` in either order.
- Open for John: a function-level `import tracemalloc` in the fetch workbook tests keeps that merge clean; the memory test is a ratio of `tracemalloc` peaks.
