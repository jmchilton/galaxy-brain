---
upstream_base_branch: release_26.2
---
# workbook_blank_rows_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:workbook_blank_rows_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2)

## Status

In implementation. Worktree: `~/projects/worktrees/galaxy/branch/workbook_blank_rows_26_2`.

No PR yet. CI not yet seen.

Workbook import stops silently at the first blank row. Plan: [workbook_blank_rows](../../../../../projects/galaxy_field_guides/blockers/workbook_blank_rows.md). No GitHub issue, by John's instruction.

## Decisions

- Base `release_26.2` at `fe84c387a65`, agreed with the sibling branch `workbook_numeric_cells_26_2`. The row loops were rewritten on 26.2 only, so an older base would conflict on merge-forward.
- This branch owns the row loops in both `_load_row_data` functions. The sibling converts cell values after the loops return.
