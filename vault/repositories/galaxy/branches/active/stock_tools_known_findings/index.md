---
upstream_base_branch: dev
parent_branch: tool_security_static_findings
related_records:
  - galaxy/branches/stock_tools_review_clean
  - galaxy/branches/tool_security_review_spec
  - galaxy/branches/stock_tools_review_clean_26_2
---
# Accepted security review findings for the framework test tools

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:stock_tools_known_findings?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_known_findings)

## Status

Head `c13165526cb`, 17 commits on `590a784bd04`, pushed to `jmchilton`; not reviewed by John. `c13165526cb` (2026-11-29, t28, John's request) quotes the inputs-JSON value in `command_reads_configfile` with `shlex.quote`; that tool is in 26.2 and dev only, so the fix lives here rather than on `stock_tools_review_clean`. It still tests that the command reads the configfile, its shell-injection high leaves the list (67 entries), and its echo low is now an `echo_value`. The known-findings check, the XSD and the 3 integration tests that use it (`test_pulsar_embedded_remote_tool_eval`, `test_remote_tool_evaluation_directory_metadata`) pass. `30d0162cee4` (2026-11-29) cherry-picks `stock_tools_review_clean`'s `exit_code_from_file` fix, so the next re-sync from the spec doesn't add its true `nested-interpreter` high to the list; the list is unchanged and its check passes. `20895ef700d` and `8bd40daccda` (2026-11-28, John's request) give the text params of `discover_long_name` and `legacy_home_probe` a sanitizer of letters, digits, `_`, `-` and `.`, so neither can name a file outside the job directory or `$HOME`. Their path-traversal entries and the `file_named_by_test` reason are gone from the list (68 entries, 89 findings). The review of each is clean; `test_long_output_name_fails_gracefully` passes with the sample tool conf; the Singularity home test was not run (no Singularity on this host). Review: `subagents/review_test_tool_sanitizers.md`. See `stock_tools_review_clean/implementation_debrief.md`, "Known failures for test tools".

## Decisions

- The list and its check live with the analyser, on a child of `tool_security_static_findings`, because `stock_tools_review_clean` doesn't carry the analyser (brief, 2026-11-28).
- The list describes dev's `test/functional/tools` after `stock_tools_review_clean`'s test-tool commits. So this branch cherry-picks those commits from `_alt_release_26_1`, which has the dev-only `collection_type_source_*` tools. The three identifier tools take the dev form from `22feb23fb4b`, as the forward-merge note says.
- The list matches the analyser on this branch. A re-sync from `tool_security_review_spec` changes some counts, and the check then fails until the list is updated in the same re-sync.
