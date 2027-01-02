---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues_incubator/sample_sheet_empty_optional_cell
  - galaxy/branches/sample_sheet_table_headers_26_2
---
# An empty cell in an optional column no longer stops the import of a sample sheet

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:sample_sheet_empty_optional_cells_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/sample_sheet_empty_optional_cells_26_2)
- [Prepared issue](../../../issues_incubator/incubating/sample_sheet_empty_optional_cell/index.md) (not filed)

## Status

- **Branch:** implemented and hardened, head `923b9c7cd6e`, 10 commits, pushed. Next is the polish.
- **PR:** none; the issue isn't filed.
- **CI:** nothing from this branch has failed on the fork. On 2027-01-02, Playwright, Integration and first startup were waiting, and API tests and four others were running.

## Background

- [Implementation debrief](implementation_debrief.md): what it does, questions for John, limits, how to merge
- [Scope evaluation](scope_evaluation.md), the second
- [Screenshots](screenshot_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): without cells that are missing from short rows.

## Base

`release_26.2` at `11dcd0b704f`. The bug is in 25.1 too, but #25540 rewrote this part of the parser for 26.2.
