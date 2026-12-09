---
upstream_base_branch: release_26.0
related_records:
  - galaxy/branches/stock_tools_review_clean
---
# [26.0] Stock tool linting fixes for tools added since 25.1

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:stock_tools_review_clean_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_review_clean_26_0)

## Status

READY for John to look at (2026-12-09, t28). Head `a8fbeff2e11` on `origin/release_26.0` `7927703cc3a`, pushed to `jmchilton`. No PR.

#25235 covered 25.1's tools and is merged forward. This branch re-runs the same static review (analyser_stock `e4da83767c8`) over release_26.0 and compares it per finding with release_25.1 after #25235. One tool needed a fix: `test/functional/tools/discover_long_name.xml` gets a sanitizer on `output_name` (letters, digits, `_`, `-`, `.`). It's a `cherry-pick -x` of the 26.1 alt's `861d02eea4a`, with a neutral message. Stock tools are identical to 25.1. The other 6 new findings are plain echoes of a value in test tools, the class #25235 left alone, and are listed on `stock_tools_known_findings`.

Tests: `test_tools.py -k test_long_output_name_fails_gracefully` passes; the XML validates against `galaxy.xsd`; Galaxy's linter output is unchanged. Review: no changes needed.

## Next branches (measured, not built)

- release_26.1: the three `collection_type_source_{conditional,digit_name,section_repeat}.xml` test tools; fixes exist on the 26.1 alt (`e968f664f70`, `d7fce338706`, `e5a54bb4015`).
- release_26.2: the 26.1 list, plus `identifier_{single,collection,all_collection_types}.xml`, which #25302's forward merge reverted to 26.2's text (fix: `22feb23fb4b`'s dev form), plus two test tools new on 26.2 with no fix yet: `command_reads_configfile.xml` and `legacy_home_probe.xml`.

## Decisions

- Target the oldest release that still needs fixes, one PR per release (John asked for a branch with fixes and a PR target, 2026-12-09).
