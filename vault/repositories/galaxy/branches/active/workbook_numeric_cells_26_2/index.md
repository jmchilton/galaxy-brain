---
upstream_base_branch: release_26.2
---
# Read numeric, date and boolean cells as text in Excel workbook imports

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:workbook_numeric_cells_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_numeric_cells_26_2)
- [Implementation debrief](implementation_debrief.md) · [Scope evaluation](scope_evaluation.md) · [Re-scope debrief](implementation_rescope_debrief.md)
- [Test challenges](test_challenges_debrief.md) · [Codex review](codex_review.md) · [Thermo-nuclear review](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md)

## Status

Hardened at `09f871346b2` and BLOCKED on a scope decision: whether to add reading an empty optional number or boolean cell of a text file as empty.

No PR.

CI not run.

## Context

Implements [workbook_numeric_names](../../../../../projects/galaxy_field_guides/blockers/workbook_numeric_names.md), a blocker for the workbook import field guide. There is no GitHub issue; John asked that none be filed.

Sibling branch `workbook_blank_rows_26_2` (another session) fixes rows dropped after a blank row from the same base commit. It owns the row loops in both `_load_row_data` functions; this branch owns cell value conversion and does not edit inside those loops. The two merge cleanly, and the numeric-name fix is complete only with both.

Alt: `workbook_numeric_cells_26_2_alt_original_scope` at `ef5e3212105`, described in [alts/original_scope.md](alts/original_scope.md).
