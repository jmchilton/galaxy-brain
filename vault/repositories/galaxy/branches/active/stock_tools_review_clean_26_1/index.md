---
upstream_base_branch: release_26.1
related_records:
  - galaxy/branches/stock_tools_review_clean_26_0
  - galaxy/branches/stock_tools_review_clean_26_2
---
# Tidy up output file names in the new collection_type_source test tools

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:stock_tools_review_clean_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_review_clean_26_1)

## Status

READY for John to look at (2026-12-09, t28). Head `ec98c73a460` on `origin/release_26.1` `26fc9f543c3`, pushed to `jmchilton`. No PR. Independent of the 26.0 branch, which reaches 26.1 by the normal forward merge.

One commit: `collection_type_source_{conditional,digit_name,section_repeat}.xml` (new in 26.1) build output file names from element keys the same way as their siblings `collection_type_source` and `collection_type_source_map_over`. Framework tests for the three tools pass (3), and so does the `collection_type_source_conditional_mapped` workflow test (1); XSD valid, linter output unchanged. Review: nothing to change.

## Decisions

- PR text and commit messages describe the change as ordinary test tool tidying (John, 2026-12-09).
