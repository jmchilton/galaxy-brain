---
upstream_base_branch: dev
parent_branch: collection_matching_typing
child_branches: subworkflow_mapping
related_records:
  - galaxy/branches/subworkflow_mapping
  - galaxy/branches/mapping_axes_clarity_correctness
  - galaxy/branches/conditional_subworkflow_map_over_26_2
  - galaxy/branches/unlinked_map_over_identifiers_26_2
---
# mapping_axes_model

- [Open PR](https://github.com/jmchilton/galaxy/compare/collection_matching_typing...mapping_axes_model?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/mapping_axes_model)

## Status

Status: `branches_implemented_needs_ci`: rebased onto `collection_matching_typing` `1fcd0d181c0` and rewritten for clarity, head `72ef0f663d0`, 3 commits (2026-12-27); not hardened or polished.

No PR.

Fork CI never started on `72ef0f663d0`; its last run, on `108d7acf0da`, also had the two commits that moved to #23676 and was green except macOS startup.

[Implementation debrief](implementation_debrief.md)

## Open questions

1. What should the system do when a conditional subworkflow is mapped over nested lists, a step inside takes a whole inner list, and the `when` values within that list differ? `dev` uses an unrelated value. The branch fails the workflow with a message. Recommended: keep that until #23676 decides how such steps run.
2. What should the system do when a step in a conditional mapped subworkflow maps over an unrelated collection? The branch keeps `dev`'s behavior: values are matched by position if they differ, or the step fails if its collection is longer. Recommended: leave it to #23676, which runs the step in every subworkflow execution.

## Decisions

- John (2026-12-27): the axis identities and their JSON form (`22dd5af308c`, `108d7acf0da`) belong to #23676, which is what uses them. They are the first two commits of `subworkflow_mapping` now.
- John (2026-12-27): the two `when` fixes go to `release_26.2` as `conditional_subworkflow_map_over_26_2`, and the mislabelled outputs as `unlinked_map_over_identifiers_26_2`. This branch drops its two `when` commits after the merge forward.
- This is the slice meant to become a PR. It was cut from `subworkflow_mapping` on 2026-09-24. The clarity pass it was waiting for was done on 2026-12-27.
- It is not a no-behavior-change slice. The first two commits fix `when` bugs that `dev` has.
- The previous head `3be5917ecf9` is the fork ref `backup/mapping_axes_model_pre_typing_rebase_20261227`. `subworkflow_mapping` was rebased onto the rewrite the same day ([debrief](../subworkflow_mapping/implementation_debrief.md)); it settles open questions 1 and 2 for steps in its model.
- 2026-11-02: the review fixes from the typo-named `mapping_axes_clarity_correctness` were folded in. The rewrite replaces them.
- Keep the truthiness checks on the enclosing structure in `map_over.py`, and leave the `matching.py` `is None` line to the parent's open question.
- It is not the same as merged #23681 (`map_over_extraction`), which extracted `galaxy.workflow.map_over` and is on `dev`.
- Standing branch: [subworkflow_mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md).
