# Review of the second scope expansion

Run via Opus 5.6 at low effort. It read the two new commits and ran no tests. **It found no serious bugs. Both problems it found in the new code are fixed, each with a test that fails without the fix.**

## Fixed

1. **A step could still say "deleted" with jobs to run.** With one job being deleted and others queued, it said "deleted", then went back to "queued". It now says "queued" all along.
2. **An opened step could miss a change to its jobs while it was loading them.** It now compares them once more after loading.
3. **Comments and commit messages** that weren't quite true.
4. **Tests** for mapped steps whose jobs are still being created, or couldn't be.

## Not done

- **A test that closing and opening a step during a request leaves one polling loop.** The store shares requests under way, so a second loop would send nothing extra.
- **Jobs in the state "stopped"** still count as finished, as in the rest of the page.
- **Subworkflow steps stay "queued" in the Steps tab.** That's finding 20, which has its own work.

<details><summary>The full review</summary>

I found no high-severity bugs. One state case should be fixed (1); the rest are low. This is from reading only; I ran no tests.

## Caused by, or left unfinished in, these commits

**1. Medium-low: `client/src/composables/useInvocationGraph.ts:304-311`. A step can still say "deleted" while jobs are unfinished.**
- `deleting` is in `SINGLE_INSTANCE_STATES`, so it returns "deleted" before the new unfinished check.
- Failure: with `track_jobs_in_database`, cancelling one queued job of a mapped step gives `{deleting: 1, queued: 1}`, shown as "deleted". Once the handler finishes, `{deleted: 1, queued: 1}` shows as "queued", so the header flips back.
- Fix: take `deleting` out of that list and treat it like `deleted` after the unfinished check. Add test rows `{deleting: 1, queued: 1}` → queued and `{deleting: 1, ok: 1}` → deleted.

**2. Low: `WorkflowInvocationStep.vue:134-143`. An opened step can keep old jobs.**
- If job states change while the first details request is in flight, the watcher skips because `stepIsTerminal` is null. Nothing rechecks when the details arrive.
- Failure: the user opens a paused step just as its job is cancelled. The header says "deleted" but the list says "paused" until the next change or reopening.
- The race existed before, at mount; it now happens at opening. Fix: compare once more after the first load. Don't simply watch `stepDetails`, which could refetch repeatedly while the summary is older.

**3. Low: test gaps in `useInvocationGraphStepStates.test.ts`.**
- `{}` is only tested with `populated_state: "ok"`. The server also sends `{}` while a mapped step's jobs are being created (`new`) or if that failed (`failed`). These now give "new" and "error" instead of "deleted". That's right, but untested.
- All rows are mapped steps, but single-job steps change too: `waiting` and `resubmitted` go from "ok" to "queued", and `stop` from "ok" to "running".
- In `WorkflowInvocationStepUpdates.test.ts`, nothing checks that closing and reopening during a request leaves only one polling loop. The code looks correct. The new close and removal tests aren't vacuous.

**4. Nits: text that isn't quite true.**
- The `getStepStateFromJobStates` JSDoc still says it returns `undefined` unless a single- or all-instance state matches.
- The first commit message omits the single-job and still-being-created changes.
- The second message and the `WorkflowInvocationSteps.vue:84` comment say states come from polled job states. Subworkflow headers use the invocation step's state, and inputs just say "workflow input". The message also omits the Debug tab, which has the same change.
- Removal test: "This starts the next request" is probably wrong, because the first poll starts as soon as the details load. The test still works.

## There before

- **Low:** `NON_TERMINAL_STATES` lacks `upload` and `stopped`, so `{ok, stopped}` says "successful". The model says a stopped job may still be collecting outputs.
- **Low:** scheduled subworkflow steps say "queued" in the Steps tab even after their jobs finish (there is a TODO in `updateStep`).

## Checked, no problem

- **Store getters:** only `WorkflowInvocationStep.vue` and its header use them. The header only uses `isLoadingInvocationStep`, for its spinner, so collapsed steps no longer show it.
- **Overview graph:** always passes `expanded`, so it behaves as before.
- **Steps and Debug tabs:** both pass `:expanded="undefined"`, so steps start collapsed and load on click. Inputs and subworkflow steps also load on opening. The first opening now briefly shows "Loading invocation step details".
- **Polling:** closing, reopening and unmounting during a request leave at most one timer.
- **Selenium:** only `test_workflow_invocation_details.py` opens steps. It clicks, then waits for the content, and its header checks use `graphStep`. `test_workflow_rerun.py` only uses the Inputs tab. Nothing relied on preloaded details.

</details>
