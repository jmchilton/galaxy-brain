---
blocking: galaxy/branches/issue_25451_runtime_output_filters
related_records:
  - galaxy/issues/25451
  - galaxy/issues_incubator/editor_lists_of_optional_datasets
---
# galaxy#25260 — Fill mapped-over outputs that a filter drops with skipped placeholders

- [View on GitHub](https://github.com/galaxyproject/galaxy/pull/25260) · author mvdbeek · base `dev` · worktree `~/projects/worktrees/galaxy/pr/25260` · [context: will John be happy?](context_assessment.md) · [planning comment draft](planning_comment_draft.md) (superseded) · round 0: [findings](review_0_findings.yml) · [comment note](johns_review_0_comment_note.md) · [PR note](johns_review_0_pr_note.md) · [default](initial_review.md) · [test challenges](test_challenges_review.md) ([debrief](test_challenges_debrief.md)) · [performance](performance_challenges_review.md) ([debrief](performance_challenges_debrief.md)) · [learning Galaxy](learning_galaxy.md) ([follow-up](learning_galaxy_followup_issue.md)) · [risks](risks.md) · [review branch](https://github.com/jmchilton/galaxy/tree/pr_25260_round_0_rev_0)

## Status

Round 0 review on `399a4617d866fc1c0ceb8b70ddb69c8d08c6407f` ready, unposted (2026-12-07): three P2s + eight P3s, nine fixed on `pr_25260_round_0_rev_0` @ `7388b2bbe13` (fork only, not pushed into PR); one filtered.

Now a draft, approved (synced 2026-12-28). New head `2920c747ec5` since the review. 2026-12-16: John commented, leaving the merge to mvdbeek; mvdbeek is happy to let it simmer.

Found 2026-12-17 while working on [issue_25451_runtime_output_filters](../../../branches/active/issue_25451_runtime_output_filters/index.md), not yet in the review: the placeholder loop over `planner.excluded_outputs()` in `actions/__init__.py` (at `2920c747ec5`) names each null placeholder with `planner.name`, which renders the output's label through Cheetah with no guard. It also builds dropped collection outputs with `known_element_identifiers`. Both read state that the output's filter guards. Take a `label="${cond.txt}"` on an output filtered to `cond['sel'] == 'b'`, and an element where the job runs `a`: `NameMapper.NotFound`. A `structured_like` an unset optional collection gives `AttributeError`. Either way the mapped run fails to create jobs. The issue_25451 branches hit this more often, since they plan collections when the first element drops the output.

Follow-up issues queued 2026-12-07: [runtime-dependent output filters](../../../issues_incubator/incubating/runtime_dependent_output_filters/index.md) and [lists of optional datasets in the editor](../../../issues_incubator/incubating/editor_lists_of_optional_datasets/index.md). The first replaces the planning comment draft, which should not be posted.
