---
upstream_base_branch: dev
parent_branch: mapping_axes_model
pr: 23676
related_records:
  - galaxy/branches/cwl_fixes_5
  - galaxy/branches/mapping_axes_model
  - galaxy/branches/conditional_subworkflow_map_over_26_2
  - galaxy/branches/collection_matching_typing
  - galaxy/branches/editor_subworkflow_map_over_tests
  - galaxy/branches/mapping_axes_clarity_correctness
  - galaxy/branches/workflow_test_timeouts
  - galaxy/branches/subworkflow_mapping_per_step_semantics
  - galaxy/branches/subworkflow_mapping_when_alignment
---
# subworkflow_mapping

- [PR #23676](https://github.com/galaxyproject/galaxy/pull/23676)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/subworkflow_mapping)
- [Compare with its parent](https://github.com/jmchilton/galaxy/compare/mapping_axes_model...subworkflow_mapping)

Brings subworkflow mapping inline between the workflow editor and the backend.

## Status

Status: `author_work`: on `mapping_axes_model` `72ef0f663d0` as 9 commits, head `833b82695e3` (2026-12-27); not hardened or polished.

PR #23676 is an open draft against `dev`, so it shows the parents' commits too, and its description hasn't been updated for the rebase.

Fork CI on `833b82695e3` is green except macOS startup, which never got a runner.

[Implementation debrief](implementation_debrief.md) · [branch review of the old version](subworkflow_mapping_branch_review.md) · [tracking history](tracking_history.md)

## Open questions

1. Should Galaxy store the axes of step outputs in the database now, or plan earlier steps again in each scheduling round? The third commit does the latter without a schema change and passes the recovery tests. Recommended: leave the migration (`8a6fb892d58`) out of the first PR, if a test with a pause and one with inner lists of different lengths over several rounds pass without it.
2. What should a job get when a `multiple="true"` input in a mapped subworkflow has two connections? Now it gets the datasets of every execution, like on the parent. Recommended: only those of its own execution, as a separate fix.
3. Should a call be able to take one `list:list` both by dataset and by inner list? It fails in the outer workflow, on the parent too, but works for `list:paired`. Recommended: yes, as a fix to matching in the parents.
4. What should a tool request record for a step whose inputs are on different axes? It now says that all of them are linked. Recommended: decide before anything reruns jobs from it; until then record the inputs of such steps as not captured.
5. Should a stored axis identity be allowed to be a bare name (`literal`)? Only tests use it. Recommended: drop it from the JSON format before anything is stored.

## Decisions

- John (2026-12-27): the axis identities and their JSON form (`22dd5af308c`, `108d7acf0da`) belong here, not in `mapping_axes_model`. They are this branch's first two commits; the head didn't change.
- Callable semantics: one child invocation, ordered axes, declared child input types don't change. They answer both cases that `mapping_axes_model` left to this branch ([details](implementation_debrief.md#the-two-cases-the-parent-deferred)).
- `subworkflow_map_over_shorter_than_inner_list` expects a `list:list` here and a `list` on the parents, because this branch changes what that workflow does.
- The head before the rebase, `77807fafe07`, is the fork ref `backup/subworkflow_mapping_pre_axes_rebase_20261227`.
- Standing branch: [subworkflow_mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md).
