---
upstream_base_branch: release_26.0
related_records:
  - galaxy/branches/stock_tools_review_clean
  - galaxy/branches/stock_tools_review_clean_26_1
  - galaxy/branches/stock_tools_review_clean_26_2
---
# Tidy up the discover_long_name test tool

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:stock_tools_review_clean_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_review_clean_26_0)

## Status

READY for John to look at (2026-12-09, t28). Head `a8fbeff2e11` on `origin/release_26.0` `7927703cc3a`, pushed to `jmchilton`. No PR.

One commit: `discover_long_name` limits the output name it takes from a text parameter to letters, digits, `_`, `-` and `.`. `test_long_output_name_fails_gracefully` passes; XSD valid; linter output unchanged. Review: nothing to change. Tools added since 25.1 were compared with 25.1's; on 26.0 this was the only one to change. The 26.1 follow-up is `stock_tools_review_clean_26_1`; 26.2 has more, measured but not built.

## Decisions

- Target the oldest release that still needs the change, one PR per release (John, 2026-12-09).
- PR text and commit messages describe the change as ordinary test tool tidying (John, 2026-12-09).
