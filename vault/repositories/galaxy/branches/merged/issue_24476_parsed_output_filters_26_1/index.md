---
pr: 24483
upstream_base_branch: release_26.1
---
# Preserve parsed tool output filters

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:issue_24476_parsed_output_filters_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_24476_parsed_output_filters_26_1)

## Status

[#24483](https://github.com/galaxyproject/galaxy/pull/24483) merged into `release_26.1` 2026-11-25 as `cc88e83d8db`; the rest of this section predates the merge.

PR open (`ready`) for [#24476](https://github.com/galaxyproject/galaxy/issues/24476), targeting release_26.1 at pushed head `ee6cad444fb`.

[#24483](https://github.com/galaxyproject/galaxy/pull/24483) opened as draft 2026-10-26 on John's launch approval.

PR [#24483](https://github.com/galaxyproject/galaxy/pull/24483) undrafted 2026-11-01; CI on `ee6cad444fb`: only red is flaky `test_library_contents::test_import_dataset_from_history` Selenium (unrelated), failed job rerun.

## Review materials

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Recommended labels](pr_tags.md)
- [Polishing debrief](polish_debrief.md)
- [Implementation and hardening debrief](implementation_debrief.md)

PR open approved by John via launch at `ee6cad444fb`.

## CI Diagnosis (`ee6cad444fb`, 2026-11-06)

Unrelated: `test_import_dataset_from_history` selection-dialog timeout (also seen on #24539 and #24347); change only touches tool_util outputs.
