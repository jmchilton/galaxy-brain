# Review of the first scope expansion

Run via Opus 5.6 at low effort. It read the two commits of the expansion and ran no tests. **It found nothing serious. The three problems it found in the new code are fixed, and one of the three missing tests was added.**

## Fixed

1. **An opened step could stay on "deleting" after Cancel.** It now keeps loading until the job is deleted.
2. **A step could keep an old state** when its job states arrived before the invocation that lists its jobs. The steps now follow both, as in 26.2, and the check that skipped unchanged job states is gone.
3. **The Debug tab missed a rerun in a subworkflow whose other jobs were all done.** It now also asks again for subworkflows with failed jobs.

Each fix has a unit test that fails without it. Another new test checks that skipped jobs don't keep the page asking.

## Not done

- **A test for job states that arrive while an input dataset loads.** Left for the test challenge step to judge.
- **A unit test of the graph on the Overview tab.** The check that could go wrong there is gone.
- **Older problems, left for the scope evaluation:** a resumed mapped step can briefly say "successful" while its other jobs are new or queued; an input that fails to load stops updates to the steps after it, which 26.2 fixes; an opened step can set one more timer after it's closed.

<details><summary>The full review</summary>

Reviewed `5319eeae895...dbdc81bc71f` by reading the code only; I ran no tests. **Nothing is serious, but fix 1 and 2 before finishing.** The three planned additions are there.

## Caused by these commits

1. **Medium: an opened step can stay on "deleting" after Cancel.** `WorkflowInvocationStep.vue:112`
   - The server sets cancelled jobs to `deleting`; the job handler makes them `deleted` about a second later.
   - The old list kept polling through `deleting`. `UNSETTLED_STATES` doesn't contain it, so polling stops there.
   - The page's own poll also treats `deleting` as terminal. If its last poll lands in that second, nothing reloads the step.
   - Fix: keep polling on `deleting` in this component only. Adding it to `UNSETTLED_STATES` could leave Report and Export disabled, because page polling would already have stopped. Add a test.

2. **Low-medium: the graph can keep an old step state.** `useInvocationGraph.ts:105, 174, 214`
   - The watcher follows only `stepsJobsSummary`, but `updateSteps` also reads `invocation.steps`, which is polled separately.
   - If the last summary arrives before the last invocation, new steps stay "queued" and subworkflow steps keep their old state.
   - On Overview, the watcher records that summary as handled, so the 3-second loop then skips those steps. The loop alone could already do this; the watcher makes it likelier.
   - Fix: watch `[invocation, stepsJobsSummary]`, as 26.2 does, and drop the `lastStepsJobsSummary` check. `updateStep` only writes changes.

3. **Low: a rerun inside a subworkflow can be missed in Debug.** `WorkflowInvocationFeedback.vue:67`
   - Subworkflows whose jobs are all terminal are skipped. If a failed mapped job there is rerun successfully, the step stays listed as failed.
   - Fix: also refetch when `errorCount(summary) > 0`.

4. **Low: test gaps.**
   - Nothing tests that skipped jobs stop the polling, which the commit message claims.
   - Nothing tests a summary arriving while an input loads, the reason `updateSteps` reads the latest one.
   - No unit test covers the Overview path (`stepsPopulated` true), where finding 2 sits.
   - The existing tests should catch losing the watcher, the "deleted" rule or the step reload.

## State by state (old list to `UNSETTLED_STATES`)

| State | Effect |
| --- | --- |
| ok, error, deleted, paused | Unchanged: settled |
| new, queued, running, waiting, resubmitted, stop | Unchanged: polled |
| skipped, failed | Now settled; correct |
| deleting | Now settled; finding 1 |
| stopped | Now settled; a runner's job can still move to ok or error, but the page stops polling there too |
| upload | Now settled, though the server calls it not ready; I found no code setting it on jobs |

## There before

- **A resumed mapped step can briefly say "successful".** With `{ok, new}` or `{ok, queued}`, no rule matches and `populated_state` "ok" is used. The watcher now makes this visible in the Steps tab.
- **One input that fails to load stops updates to all later steps.** The watcher now retries on each poll. 26.2 carries on past the failed input.
- **`pollStepUntilTerminal` (line 141) can set a timer after unmount**, or run two loops if a step settles and restarts within 3 seconds.

## Checked, no problem found

- **Overlapping updates:** tool steps are written without an await in between, and the slower input load is discarded. The cost is a duplicate input request.
- **Reactivity:** `jobs` and `state` changes reach the step component.
- **Step reload:** no loop, because only `graphStep.jobs` triggers it. Steps without `graphStep`, and subworkflow steps, are skipped. Single-job steps make one mostly needless request per change. Collapsed steps reload too, as they already did when polling.
- **"Deleted" rule:** error, running and paused still win, and it agrees with Debug's `errorCount`. Only the rare `failed` plus `deleted` shows "deleted".

</details>
