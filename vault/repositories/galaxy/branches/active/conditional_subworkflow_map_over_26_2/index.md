---
upstream_base_branch: release_26.2
related_records:
  - galaxy/branches/conditional_subworkflow_nested_list_26_2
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

All of them are laid out on a [decision page](https://claude.ai/artifact/PuKnR4V7j4YdCSJVEN1fqb) (private to John), reviewed by Codex and Antigravity.

1. Settled upstream: when a step in a mapped subworkflow can't be scheduled, the subworkflow's own invocation now fails with its parent, and only the parent schedules it. That is mvdbeek's [#25608](https://github.com/galaxyproject/galaxy/pull/25608), merged into `release_26.0` on 2026-12-30 and not yet merged forward to `release_26.2`. Open this branch's PR after that, and rerun its tests on the result: both change `workflow/modules.py` and `tools/execute.py`.
2. When `when` values differ and a step inside takes whole inner lists, what should happen for an empty inner list? It has no value. The branch fails the invocation. The base used a value by position, which was sometimes right, for example for `[[true], [false, false], []]`. Recommended: skip the step for that list, because the subworkflow ran for none of its elements.
3. When a step takes a whole inner list with both true and false values, should the invocation fail? Recommended: yes, as the branch does, once #25608 is in `release_26.2`.
4. Can a step that maps over an unrelated collection keep being matched by position? With nested lists, some workflows that finish today would change or fail. Recommended: yes, until #23676.
5. How should the rest be split? Recommended: skipped nested subworkflows and the `IndexError` with agreeing values each on their own branch now, and the rule for differing values last.

## Issues

The first is filed, the others are drafts. Each matches one fix here. Once John files them, cite the numbers in the description's opener.

- [#25644](https://github.com/galaxyproject/galaxy/issues/25644): filed. Its fix is also on its own in [`conditional_subworkflow_nested_list_26_2`](../conditional_subworkflow_nested_list_26_2/index.md).
- [mapped_subworkflow_longer_inner_list_fails](../../../issues_incubator/incubating/mapped_subworkflow_longer_inner_list_fails/index.md)
- [skipped_nested_subworkflow_skips_later_steps](../../../issues_incubator/incubating/skipped_nested_subworkflow_skips_later_steps/index.md)

## Decisions

- John (2026-12-27): fix this on `release_26.2`, separately from the axes work. Ported from the first two commits of `mapping_axes_model`.
- John (2026-12-27): polish it. The hardening process was skipped.
- After this merges forward to `dev`, `mapping_axes_model` drops its first two commits.
