---
upstream_base_branch: release_26.2
---
# Workflow launch links and public preview/import coverage

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:selenium_workflow_preview_import_26.2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_preview_import_26.2)

## Status

READY: hardened and pushed at `ef7bf72fdea9` on `release_26.2` (base `7a7c1576f94c`), with passing baseline coverage first and both browser backends verified.

PR not opened.

Fork CI on `ef7bf72fdea9` (2026-11-01): only failed job is flaky unit `test_cached_tool::test_edited_tool_files_sees_edit_made_while_populating` (unrelated, also red on other branches); promoted.

## Decisions

- 2026-12-26, John: keep this on `release_26.2`; missing tests count as a bug. #24618 landed the TRS launch-link fixes, so rebase, keep only what 26.2 still lacks, then re-harden and polish.

## Handoff

[Implementation debrief](implementation_debrief.md) records the extracted tests/helpers, TRS launch-link fixes, validation and retained combined scope. John chose to keep this batch together on `release_26.2`; the queued issue's suggested older-release backport remains separate.
