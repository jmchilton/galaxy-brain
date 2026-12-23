---
upstream_base_branch: release_26.2
---
# Read numeric, date and boolean cells as text in Excel workbook imports

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:workbook_numeric_cells_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2)

## Status

Implementation in progress from `fe84c387a65`.

No PR.

CI not run.

## Context

Implements [workbook_numeric_names](../../../../../projects/galaxy_field_guides/blockers/workbook_numeric_names.md), a blocker for the workbook import field guide. There is no GitHub issue; John asked that none be filed.

Sibling branch `workbook_blank_rows_26_2` (another session) fixes rows dropped after a blank row from the same base commit. It owns the row loops in both `_load_row_data` functions; this branch owns cell value conversion and does not edit inside either loop. The two branches should merge cleanly.
