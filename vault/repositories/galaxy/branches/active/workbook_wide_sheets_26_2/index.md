---
upstream_base_branch: release_26.2
parent_branch: workbook_blank_rows_26_2
---
# workbook_wide_sheets_26_2

- [Open PR](https://github.com/jmchilton/galaxy/compare/workbook_blank_rows_26_2...jmchilton:galaxy:workbook_wide_sheets_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_wide_sheets_26_2)

## Status

In implementation. Worktree: `~/projects/worktrees/galaxy/branch/workbook_wide_sheets_26_2`.

No PR.

CI not run.

## Context

Makes workbook parsing memory follow the filled cells in mapped columns instead of rows times sheet width. Plan: [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md). John decided this is an ordinary memory bug worked on in public; that decision covers this bug only.

Branched from `workbook_blank_rows_26_2` at `d19f6b3acf9`, which rewrote the readers this changes.
