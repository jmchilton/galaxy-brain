---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/sample_sheet_header_not_checked
---
# Sample sheet tables are read by their header, or completely without one

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:sample_sheet_table_headers_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/sample_sheet_table_headers_26_2)
- [Prepared issue](../../../issues_incubator/incubating/sample_sheet_header_not_checked/index.md) (not filed)

## Status

- **Branch:** implemented and hardened, head `44d7245e3e3`, 22 commits, pushed. Next is polishing.
- **PR:** none; the issue isn't filed.
- **CI:** still running on the fork. Nothing has failed since `c8619833c60`, where the client tests, client linting and OpenAPI linting passed.

The [implementation debrief](implementation_debrief.md) has the questions for John.

## Alternatives

- [Original scope](alts/original_scope.md): without uploads with short rows, and without extra columns beside untitled identifiers in Excel files.

## Base

`release_26.2` at `6452a70cad8`. The bug is in 25.1 too, but the check of a pasted header, its message and the error for a refused upload are only in 26.2.
