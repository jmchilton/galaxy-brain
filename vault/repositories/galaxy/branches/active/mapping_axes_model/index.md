---
upstream_base_branch: dev
parent_branch: collection_matching_typing
child_branches: subworkflow_mapping
related_records:
  - galaxy/branches/subworkflow_mapping
  - galaxy/branches/mapping_axes_clarity_correctness
---
# mapping_axes_model

- [Open PR](https://github.com/jmchilton/galaxy/compare/collection_matching_typing...mapping_axes_model?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/mapping_axes_model)

## Status

Status: `branches_need_decision`: rebased onto `collection_matching_typing` `1fcd0d181c0` and rewritten for clarity as 5 commits, head `108d7acf0da` (2026-12-27); not hardened or polished.

No PR.

Fork CI is queued on `108d7acf0da`; locally 718 unit, 227 API and 24 framework workflow tests pass, including `test_invocation_double_map_over`.

[Implementation debrief](implementation_debrief.md)

## Open questions

1. What should the system do when a conditional subworkflow is mapped over nested lists, a step inside takes a whole inner list, and the `when` values within that list differ? `dev` uses an unrelated value. The branch fails the workflow with a message. Recommended: keep that until #23676 decides how such steps run.
2. What should the system do when a step in a conditional mapped subworkflow maps over an unrelated collection? The branch keeps `dev`'s behavior: values are matched by position if they differ, or the step fails if its collection is longer. Recommended: leave it to #23676, which runs the step in every subworkflow execution.
3. Should the last two commits (axis identities and their JSON form), which nothing calls yet, be in this PR? Recommended: move them to the start of #23676, so this PR is two bug fixes and the model they rest on.
4. Should a stored axis identity be allowed to be a bare name (`literal`)? Only tests use it. Recommended: drop it from the JSON format before anything is stored.
5. Should the wrong output identifiers for tools run with linked and unlinked collections together be fixed on their own? This is an existing `dev` bug that mislabels data without an error ([details](implementation_debrief.md#an-existing-bug-not-fixed)). Recommended: yes, as a separate bug fix.

## Decisions

- This is the slice meant to become a PR. It was cut from `subworkflow_mapping` on 2026-09-24. The clarity pass it was waiting for was done on 2026-12-27.
- It is not a no-behavior-change slice. The first two commits fix `when` bugs that `dev` has.
- The previous head `3be5917ecf9` is the fork ref `backup/mapping_axes_model_pre_typing_rebase_20261227`. `subworkflow_mapping` was rebased onto the rewrite the same day ([debrief](../subworkflow_mapping/implementation_debrief.md)); it settles open questions 1 and 2 for steps in its model.
- 2026-11-02: the review fixes from the typo-named `mapping_axes_clarity_correctness` were folded in. The rewrite replaces them.
- Keep the truthiness checks on the enclosing structure in `map_over.py`, and leave the `matching.py` `is None` line to the parent's open question.
- It is not the same as merged #23681 (`map_over_extraction`), which extracted `galaxy.workflow.map_over` and is on `dev`.
- Standing branch: [subworkflow_mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md).
