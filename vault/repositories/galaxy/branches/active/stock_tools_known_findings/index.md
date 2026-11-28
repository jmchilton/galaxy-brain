---
upstream_base_branch: dev
parent_branch: tool_security_static_findings
related_records:
  - galaxy/branches/stock_tools_review_clean
  - galaxy/branches/tool_security_review_spec
---
# Accepted security review findings for the framework test tools

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:stock_tools_known_findings?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_known_findings)

## Status

Head `bb67a7136b0`, 13 commits on `590a784bd04`, pushed to `jmchilton`; not reviewed by John. See `stock_tools_review_clean/implementation_debrief.md`, "Known failures for test tools".

## Decisions

- The list and its check live with the analyser, on a child of `tool_security_static_findings`, because `stock_tools_review_clean` doesn't carry the analyser (brief, 2026-11-28).
- The list describes dev's `test/functional/tools` after `stock_tools_review_clean`'s test-tool commits. So this branch cherry-picks those commits from `_alt_release_26_1`, which has the dev-only `collection_type_source_*` tools. The three identifier tools take the dev form from `22feb23fb4b`, as the forward-merge note says.
- The list matches the analyser on this branch. A re-sync from `tool_security_review_spec` changes some counts, and the check then fails until the list is updated in the same re-sync.
