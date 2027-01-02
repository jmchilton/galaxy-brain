---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues_incubator/sample_sheet_header_not_checked
  - galaxy/branches/sample_sheet_empty_optional_cells_26_2
---
# Sample sheet tables are read by their header, or completely without one

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:sample_sheet_table_headers_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/sample_sheet_table_headers_26_2)
- [Prepared issue](../../../issues_incubator/incubating/sample_sheet_header_not_checked/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `ccf2c4adcc1`, 26 commits, pushed.
- **PR:** none; the issue isn't filed.
- **CI:** nothing has failed on the fork. On 2027-01-02, Playwright, Integration and the build of the docs were still running.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), which has the questions for John
- [Reviews during the polish](subagents/polish_review.md)

## Background

- [Implementation debrief](implementation_debrief.md): what it does, limits, how to merge
- [Scope evaluation](scope_evaluation.md), the second
- [Screenshots](screenshot_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): without uploads with short rows, and without extra columns beside untitled identifiers in Excel files.

## Base

`release_26.2` at `6452a70cad8`. The bug is in 25.1 too, but the check of a pasted header, its message and the error for a refused upload are only in 26.2.
