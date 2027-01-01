# Re-scope debrief

The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended one expansion, and it's in: the **Debug** tab also lists subworkflow steps with failed or deleted jobs. Before, a run that only failed inside a subworkflow, as in the issue's screenshot, listed no step there.

- **Code:** `WorkflowInvocationFeedback.vue` gets the jobs summary of each subworkflow's invocation when the tab opens. The text says "at least one failed or deleted job".
- **Added beyond the recommendation:** the listed subworkflow is shown as "failed" (or "deleted") in red, by `failedSubworkflowStep.ts`. Without that it said "queued" under "Steps with Errors".
- **Test:** a Selenium test with one failing and one working subworkflow, with a screenshot. No unit test: 26.1 already has a `WorkflowInvocationFeedback.test.ts`, and a new one here would conflict with it.
- **Previous version:** [`alts/original_scope.md`](alts/original_scope.md).
- **Review:** [`subagents/rescope_review.md`](subagents/rescope_review.md).

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/invocation_failed_jobs_text_26_0/differential-review/snapshots/20261231T231135Z-implementation-3b2b73e7159c.json
  implementation @ 3b2b73e7159c vs origin/release_26.0 (merge-base cbdbf29e0cb3)
  since 20261231T223902Z-implementation-a3c8e1d70d4b:
    commits: 0 same, 0 rebased, 0 changed, 4 new, 2 dropped
    hunks:   0 carried, 2 changed, 16 new, 11 dropped
    new     5ba1d5c64567 Move the invocation page's jobs progress text into a function
    new     a832210d131b Baseline tests for the invocation page's jobs progress text
    new     666e8e3e1549 Say in the invocation page's jobs progress bar how many jobs failed
    new     3b2b73e7159c List subworkflow steps with failed jobs in the invocation page's Debug tab
```
