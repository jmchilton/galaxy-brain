# Normal review

Run on `b14427b2f5b`. It found nothing serious. I acted on four findings:

- **The jobs bar now says how many jobs are paused:** "1 failed, 1 paused, 1 of 2 jobs finished." The branch had removed the signs that the run is still going, and put nothing in their place.
- **Polling can't start again after the page is closed** while a request is under way. That gap is older than the branch, but runs with paused jobs are the most exposed to it.
- A redundant condition is gone, and a unit test restores its data in `afterEach`.

Not acted on:

- **No test for the Debug tab's refresh of subworkflow jobs:** left to the test challenge.
- **An unsent error report is lost if jobs are resumed elsewhere while it's being written:** rare, and the user resumes the jobs themselves.
- **An expanded step keeps saying "paused" after a cancel or resume:** older than the branch. Left to the scope evaluation.
- **Metrics aren't fetched again after a resume**, and a second **Cancel** button never renders: both older than the branch.

<details><summary>Review</summary>

Paths are under `client/src/components/WorkflowInvocationState/`.

**Caused by this branch**

1. **Low-medium: a run with only paused jobs looks stalled, with no explanation.** `WorkflowInvocationState.vue:365` and `isPolling` (line 277) remove the blinking dots and the spinner, but `jobsProgressText.ts` never mentions paused jobs. A run paused with no failed job (over quota, say) has no Debug tab either, so it reads just "1 of 2 jobs complete." over a part-yellow bar.
2. **Low: no test covers commit b14427b2f5b.** The new E2E test should pass without it: Cancel sets the state to `cancelling`, which unmounts the tab, and remounting reloads everything. The refresh matters when the tab stays mounted, for example when a cancelled parent's subworkflow jobs are deleted slightly later, or resumed jobs finish between two slow polls.
3. **Low: an unsent error report can be lost.** If a poll sees jobs resumed (from another browser tab, say), `canSubmitFeedback` turns false and the form unmounts with its text.
4. **Nit: redundant condition at `WorkflowInvocationState.vue:112-116`.** Every terminal summary passes `isSettled`.
5. **Nit: the 10-second polling test restores shared state on its last line**, so a failure there leaks into later tests.

**There before**

6. **Low: polling can leak after unmount.** A request in flight reaches `scheduleJobStatesPoll()` and sets a new timer. `pollStepStatesUntilTerminal` has the same gap.
7. **Low: an expanded step keeps showing "paused" after a cancel or resume.** `WorkflowInvocationStep.vue:23` counts `paused` as terminal, so the cached step details aren't fetched again, while the step header does update.
8. **Low: Metrics are fetched only when the invocation id changes**, so they go stale after a resume, as they already did for running jobs.
9. **Nit:** the second Cancel button (`!props.isFullPage`) sits inside a `BNav` shown only when `isFullPage`, so it never renders.

**Checked, no problem found:** one timer after a resume, a cancel or a new `invocationId`; failed requests don't stop the loop; a rerun resumes its dependents at once, so the next slow poll sees it; the Overview graph's own loop sends no job requests and has to keep running while jobs are paused.

</details>
