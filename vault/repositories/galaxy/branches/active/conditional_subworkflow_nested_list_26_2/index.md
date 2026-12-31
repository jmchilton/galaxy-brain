---
upstream_base_branch: release_26.2
related_records:
  - galaxy/branches/conditional_subworkflow_map_over_26_2
  - galaxy/issues/25644
---
# conditional_subworkflow_nested_list_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:conditional_subworkflow_nested_list_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_nested_list_26_2)
- [Issue #25644](https://github.com/galaxyproject/galaxy/issues/25644) · [implementation debrief](implementation_debrief.md)

## Status

Status: `branches_implemented_needs_ci`: hardening in progress.

No PR.

Fork CI is running.

## Decisions

- John (2026-12-31): split the fix for #25644 out of [`conditional_subworkflow_map_over_26_2`](../conditional_subworkflow_map_over_26_2/index.md), push it, harden and polish it, and file the issue.
- Not in this branch: the `IndexError` for a longer inner list, the "Cannot tell whether to run or skip this step" failure, and skipped nested subworkflows. They stay in `conditional_subworkflow_map_over_26_2`, and some are waiting on John's decisions there.
