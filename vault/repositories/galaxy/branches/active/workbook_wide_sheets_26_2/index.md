---
upstream_base_branch: release_26.2
parent_branch: workbook_blank_rows_26_2
---
# workbook_wide_sheets_26_2

- [Open PR](https://github.com/jmchilton/galaxy/compare/workbook_blank_rows_26_2...jmchilton:galaxy:workbook_wide_sheets_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2)

## Status

Status: `branches_ready_for_final_review`. Polished at head `c75c5e791bd`, three commits on `workbook_blank_rows_26_2` at `381cb084ddf`. Worktree: `~/projects/worktrees/galaxy/branch/workbook_wide_sheets_26_2`.

No PR. John has not approved opening one.

Fork CI on `c75c5e791bd` is pending with nothing failed yet; the run on `31b1d27b167` had no failures before a rebase cancelled ten of its workflows.

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md)

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Normal review](subagents/normal_review.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md)

## Context

Makes workbook parsing memory follow the filled cells in mapped columns instead of rows times sheet width. Plan: [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md).

Stacked on `workbook_blank_rows_26_2`, which rewrote the readers this changes. That branch lands first and this follows it; `workbook_numeric_cells_26_2` is independent.

## Decisions

- John decided this is an ordinary memory bug, worked on in public; that decision covers this bug only.
- There is no GitHub issue. John has given no instruction about filing one.
- Merges cleanly with `workbook_numeric_cells_26_2` at `1da1c333ef8` in either order.
- Open for John:
  - A function-level `import tracemalloc` in the fetch workbook tests keeps the merge with `workbook_numeric_cells_26_2` clean. The alternative is a top-level import and a one-line conflict.
  - The memory test is a ratio of `tracemalloc` peaks with a bound of 1.5 (1.04 here, 3.24 on the parent), not a count of cells.
  - The two cell-count tests in the baseline commit pass on the parent, so they guard the parent's property. They could move to the parent.
  - The description opens with "Follow-up to" the parent's branch link, since the parent has no PR number yet. Whether this opens stacked on the parent or against `release_26.2` after the parent merges.
  - Whether to file an issue for this, and for the follow-up below.
  - The Excel reader's private openpyxl `_cells` is the parent's question; this branch follows whatever is decided there.
- Data fetch rows carry every column name, `None` where a text line is shorter than the header, following the parent's last commit. `read_data_rows` leaves those names out, as sample sheets expect, and the fetch caller fills them in.
- Follow-up, not on this branch: some data fetch header combinations make `parse()` raise an `AssertionError` or a pydantic `ValidationError` instead of a request error. The same on the parent.
