---
upstream_base_branch: release_26.0
child_branches: invocation_paused_jobs_settled_26_0
related_records:
  - galaxy/issues_incubator/invocation_page_hides_failed_jobs
  - galaxy/issues_incubator/invocation_page_paused_jobs_as_running
---
# Say on the invocation page that jobs failed

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:invocation_failed_jobs_text_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/invocation_failed_jobs_text_26_0)
- [Prepared issue](../../../issues_incubator/incubating/invocation_page_hides_failed_jobs/index.md) (not filed)

## Status

- **Branch:** polished at `ae423c86e61`, with no code changes since hardening; waiting for John's final review.
- **PR:** none, and the issue isn't filed, so the description still needs its number.
- **CI:** still running on the fork when polishing ended, with no failures so far.

## Pull request

- [Polish debrief](polish_debrief.md), with three questions for John
- [Description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Implementation debrief](implementation_debrief.md)

## Decisions

- **Base `release_26.0`:** the oldest release still inside the one-year window (25.1.0 is from 2025-12-12), and the fix is a small text change. It merges cleanly into 26.1, with one small conflict in 26.2, and needs a port by hand on `dev`.
- **Wording:** "1 failed, 8 of 8 jobs finished." Failures first, because a narrow bar cuts off the end of its text. "finished" instead of "complete", which reads as success. Without failures the text stays "8 of 8 jobs complete."
- **Deleted jobs are named separately:** "1 failed, 2 deleted, 8 of 8 jobs finished." Cancelling a run deletes its unfinished jobs, and calling those failed would be wrong. The page's graph and step headers also say "deleted". The bar's red part still covers both, and the invocation list on `dev` still calls both "failed".
- **Scope expanded twice:** first, the Debug tab also lists subworkflow steps with failed or deleted jobs. Second, the page finds steps by `order_index`, so it no longer blames the wrong step when an earlier one never started (a backport from `dev`). The versions before each are [`alts/original_scope.md`](alts/original_scope.md) and [`alts/first_rescope.md`](alts/first_rescope.md).
- **One small conflict in 26.2, accepted:** in `WorkflowInvocationFeedback.vue`, from the second expansion. Keep 26.2's two lines and change the first lookup to `findInvocationStep(Number(index))`.
- **Separately tracked:** the client treats paused jobs as still running, so the Debug tab is missing, Cancel stays and polling never stops. That has its own row in the findings triage and is out of scope here.
