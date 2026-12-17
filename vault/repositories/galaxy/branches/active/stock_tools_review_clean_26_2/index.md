---
upstream_base_branch: release_26.2
related_records:
  - galaxy/branches/stock_tools_review_clean
  - galaxy/branches/stock_tools_review_clean_26_0
  - galaxy/branches/stock_tools_review_clean_26_1
  - galaxy/branches/stock_tools_known_findings
---
# Tidy up the identifier, configfile and home probe test tools on 26.2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:stock_tools_review_clean_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_review_clean_26_2)

## Status

READY for John to look at (2026-12-17, t28); John settled the three open decisions the same day (below). Head `2ec42af79da` on `origin/release_26.2` `83352de1b38`, pushed to `jmchilton`. No PR. Independent of the 26.0 and 26.1 branches: no shared files, and both merge into it, and it into dev, without conflicts.

Three commits (5 files, +18/-5), each file byte-identical to `stock_tools_known_findings`:
- `3a4af0681bc`: `identifier_single`, `identifier_collection` and `identifier_all_collection_types` echo each element identifier with `shlex.quote`; output text unchanged. The 26.2 step (#25302) had kept 26.2's own versions of these.
- `3bc879d82e7`: `command_reads_configfile` (new in 26.2) writes the value it reads back with `shlex.quote`; same output line.
- `2ec42af79da`: `legacy_home_probe` (new in 26.2) limits its probe name to letters, digits, `_`, `-` and `.`; the test's names are unchanged.

The `collection_type_source_*` tools and `discover_long_name` are identical to 26.1 and 26.0, so the pending 26.1 and 26.0 branches reach 26.2 by forward merge. Three new `parameters/gx_*` tools are left unchanged. Framework tests 3/3, API tests using the identifier tools 19/19, `test_tool_evaluation[command_reads_configfile]` in 3 integration classes; XSD valid; linter output unchanged. `legacy_home_probe`'s only test needs Singularity, which this host lacks; its name handling was checked by a script instead. Review: commit wording only, fixed before the push.

## Decisions

- PR text and commit messages describe the change as ordinary test tool tidying (John, 2026-12-09).
- Target the oldest release that still needs each change, one PR per release (John, 2026-12-09).
- Identifier tools use `shlex.quote` rather than the IUC identifier regex, an exception to the 2026-11-28 test-tool rule, because 26.2's API tests check the raw identifier text (John, 2026-12-17).
- `legacy_home_probe` needs no local Singularity run; the script check here plus CI is enough (John, 2026-12-17).
- `gx_repeat_optional`, `gx_section_underscore_name` (plain echoes, the low class accepted on earlier releases) and `gx_color_optional_no_default` (analyser false positive) stay as accepted findings (John, 2026-12-17).
