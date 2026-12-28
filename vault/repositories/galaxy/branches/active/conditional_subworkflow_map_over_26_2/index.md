---
upstream_base_branch: release_26.2
related_records:
  - galaxy/branches/mapping_axes_model
  - galaxy/branches/subworkflow_mapping
---
# conditional_subworkflow_map_over_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:conditional_subworkflow_map_over_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2)
- [PR description](pr_description.md) · [titles](pr_titles.md) · [tags](pr_tags.md) · [checklist](pr_checklist.md) · [polish debrief](polish_debrief.md) · [implementation debrief](implementation_debrief.md)

## Status

Status: `branches_ready_for_final_review`: polished but not hardened, with two of nine checklist items waiting on the questions below; head `6d75b15e341`, three commits on `release_26.2` `6724495c325`.

No PR.

Fork CI on `6d75b15e341` is green except macOS startup, which got no runner.

## Open questions

1. When a step in a mapped subworkflow can't be scheduled, should the subworkflow's own invocation stop too? Today only the parent is marked failed. The scheduler then runs the subworkflow by itself, without the mapping or the `when` values, so the step's jobs run even for datasets that should be skipped. `release_26.2` does this too, but on this branch workflows that used to complete can now reach it. Recommended: yes, as a separate fix on `release_26.2` that lands before or with this one. Drafted as [failed_workflow_keeps_running_subworkflow](../../../issues_incubator/incubating/failed_workflow_keeps_running_subworkflow/index.md).
2. When `when` values differ and a step inside takes whole inner lists, what should happen for an empty inner list? It has no value. The branch fails the invocation. The base used a value by position, which was sometimes right, for example for `[[true], [false, false], []]`. Recommended: skip the step for that list, because the subworkflow ran for none of its elements.

## Issues

Drafted, not filed. Each matches one fix here. Once John files them, cite the numbers in the description's opener.

- [conditional_subworkflow_nested_list_wrong_datasets](../../../issues_incubator/incubating/conditional_subworkflow_nested_list_wrong_datasets/index.md)
- [mapped_subworkflow_longer_inner_list_fails](../../../issues_incubator/incubating/mapped_subworkflow_longer_inner_list_fails/index.md)
- [skipped_nested_subworkflow_skips_later_steps](../../../issues_incubator/incubating/skipped_nested_subworkflow_skips_later_steps/index.md)

## Decisions

- John (2026-12-27): fix this on `release_26.2`, separately from the axes work. Ported from the first two commits of `mapping_axes_model`.
- John (2026-12-27): polish it. The hardening process was skipped.
- After this merges forward to `dev`, `mapping_axes_model` drops its first two commits.
