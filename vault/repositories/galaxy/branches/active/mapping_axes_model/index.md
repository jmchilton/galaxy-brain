---
upstream_base_branch: dev
related_records:
  - galaxy/branches/subworkflow_mapping
  - galaxy/branches/mapping_axes_clarity_correctness
  - galaxy/branches/collection_matching_typing
---
# mapping_axes_model

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:mapping_axes_model?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/mapping_axes_model)

## Status

Head `3be5917ecf9` (pushed): the foundation slice of #23676, 9 commits rebased onto `dev` `38dc259318c` on 2026-11-02; it merges cleanly with `dev` as of 2026-12-26, and there is no worktree.

No PR.

Fork CI on `3be5917ecf9` is green except API tests: `test_invocation_double_map_over` fails with "Condition values do not match outer collection elements", not fixed.

## Decisions

- The first 7 commits model collection mapping as ordered axes, serialize and hydrate axis references, and type the matching layer; the last 2 are the review fixes. The pre-rebase tip `a6bb814032f` is kept as the fork ref `mapping_axes_clarity_correctness`; the rebase only folded in its make format commit.
- This is the slice meant to become a PR. It was cut from `subworkflow_mapping` on 2026-09-24, which was then rebased onto it. It is marked "not yet intelligible, needs a clarity pass" (deleted `workflow_core/WORK_GRAPH.md`, 2026-10-01).
- It is not a pure no-behavior-change slice: without #23676's planner path it needs `3be5917ecf9` (was `a6bb814032f`), which indexes inherited conditions by outer element. #23676 doesn't need that commit, but it carries `174e74528bd`, cherry-picked as `77807fafe07`.
- 2026-11-02: the review fixes from the typo-named `mapping_axes_clarity_correctness` were folded in by fast-forward.
- It is not the same as merged #23681 (`map_over_extraction`), which extracted `galaxy.workflow.map_over` and is on `dev`.
- Standing branch: [subworkflow_mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md).
