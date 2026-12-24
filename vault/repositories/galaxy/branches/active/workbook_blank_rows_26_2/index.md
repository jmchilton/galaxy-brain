---
upstream_base_branch: release_26.2
child_branches: workbook_wide_sheets_26_2
---
# workbook_blank_rows_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:workbook_blank_rows_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/workbook_blank_rows_26_2)

## Status

Status: `branches_implemented_needs_ci`. READY; re-scoped once and hardened twice. Head `1da06440452`. Alt: `workbook_blank_rows_26_2_alt_original_scope`. Worktree: `~/projects/worktrees/galaxy/branch/workbook_blank_rows_26_2`.

No PR yet, and none to be opened without John's say.

CI on the fork at `d19f6b3acf9`: `Python linting` and `Test Galaxy packages` failed on two mypy errors in `test_fetch_workbooks.py`; `macOS startup` failed after its jobs were cancelled; unit, tool and Tool Shed tests passed. `1da06440452` annotates the two row lists (`make mypy` clean locally). CI on that head not yet seen.

Workbook import no longer stops silently at the first blank row. Blank rows are skipped, and a row with an identifier but no link is rejected by row number, in both the fetch and sample sheet parsers. Plan: [workbook_blank_rows](../../../../../projects/galaxy_field_guides/blockers/workbook_blank_rows.md). No GitHub issue, by John's instruction.

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Re-scope](implementation_rescope_debrief.md) · [Research](brain_research.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · Alt: [original scope](alts/original_scope.md) · Round 1 hardening: [earlier_drafts/1/](earlier_drafts/1/)

## Decisions

- Base `release_26.2` at `fe84c387a65`, agreed with the sibling branch `workbook_numeric_cells_26_2`. The row loops were rewritten on 26.2 only, so an older base would conflict on merge-forward.
- This branch owns the row loops in both `_load_row_data` functions. The sibling converts cell values after the loops return. The two heads merge cleanly in either order.
- Open for John:
  - The Excel reader uses openpyxl's private `Worksheet._cells`. The alt avoids it at the cost of a 1000-blank-row cutoff.
  - Rows holding only added metadata are skipped without a message.
  - Whether to backport to 25.1-26.1 as a separate branch.
