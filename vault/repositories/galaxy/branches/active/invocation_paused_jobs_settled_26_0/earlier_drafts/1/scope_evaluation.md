# Scope evaluation

**Recommendation: expand it a little.** Keep everything that's there, and add what makes an open page right after the user resumes or cancels paused jobs:

1. **Steps tab:** its step headers follow the jobs while the tab is open.
2. **Opened steps:** the list of jobs in a mapped step is loaded again when its jobs change.
3. **Mapped steps with some successful and some deleted jobs** are shown as "deleted", not "successful".

It's about 25 lines in three files, without tests. All three came up in the reviews as older problems. This branch makes them easier to notice: it keeps **Cancel** for paused jobs, opens the **Debug** tab while jobs are paused, and removes the signs that the run is still going. So what the page then shows looks final.

Run via Opus 5.6 at low effort. This is the first evaluation of this branch. It comes from reading the code and the reviews. I ran only trial merges, including one with a throwaway sketch of the three additions. The sketch wasn't tested, and no code changed.

**Separate from this branch:** after a failed plain job is rerun successfully, the page still says "1 failed". That's a server problem and should get its own row in the triage ([below](#link-the-step-to-the-rerun-job)).

## Possible Decompositions

The branch adds 404 lines, 289 of them tests and a test workflow. It could split into three PRs, in this order:

1. **Polling stops once the page is closed:** the second commit and its test. It fixes an older bug and needs nothing else.
2. **Paused counts as settled:** the third commit and the baseline tests. It has the tabs, the slower polling, the jobs bar text and the E2E test.
3. **The Debug tab stays current:** the last commit. It needs 2, because without it the tab is never open while jobs can change.

The recommended additions would join 3. They could also land before 2, as fixes of their own, except that the Debug tab's part of the change needs 2.

## Scopes considered

### As implemented

With only paused jobs left, **Debug** shows if a job failed, **Report** and **Export** are enabled, **Cancel** stays, and the page polls every 10 seconds. The Debug tab stays open and up to date when jobs are resumed or cancelled.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue as written</li><li>Reviewed three times, with unit tests and an E2E test</li><li>Only one conflict in 26.1</li></ul> | <ul><li>After a resume or cancel, the Steps tab still says "paused" until it's opened again</li><li>A partly cancelled mapped step is listed under "Steps with Errors" as "successful"</li><li>The Debug tab has its own code to refresh the steps, which 26.2 has in `useInvocationGraph`</li></ul> |

### The open page follows a resume or cancel (recommended)

As implemented, plus the three additions above.

| Pros | Cons |
| --- | --- |
| <ul><li>The Steps tab, Debug tab and jobs bar agree after the user acts on paused jobs</li><li>The refresh sits in `useInvocationGraph`, as in 26.2, and replaces one of the Debug tab's two watchers</li><li>The second and third additions fix bugs that `dev` still has</li><li>Also stops endless requests for skipped steps (see details)</li></ul> | <ul><li>Two more conflicts each in 26.2 and `dev`, in a file where their code mostly wins</li><li>"Deleted" for a mapped step with one deleted job also shows in the graph, in every run</li><li>Two more files to review on a release branch</li></ul> |

<details><summary>What to change</summary>

**1. Step headers.** In `useInvocationGraph.ts`, watch `stepsJobsSummary` and call `updateSteps` once the workflow is loaded. Then drop the Debug tab's watcher on `props.stepsJobsSummary`.

- Don't call `loadInvocationGraph` from the watcher. It sets `loading`, and the Steps tab then replaces its list with a spinner and closes opened steps.
- An update can overlap with an earlier one that is still loading an input dataset, and the earlier one can then write older states. 26.2 prevents that with `rerunWhileBusy`, from #24138. That helper's file doesn't exist on 26.0, so a small guard here is enough.
- The graph on the Overview tab keeps its own loop on 26.0. The watcher would also give it the last job states, which its loop can miss when it stops.

**2. Opened steps.** In `WorkflowInvocationStep.vue`, load the step again when `graphStep.jobs` changes and the step isn't already being polled. This depends on 1.

- It matters for mapped steps. A step with a single job shows that job's own page, which updates by itself.
- Don't just take `paused` out of `TERMINAL_JOB_STATES`. The Steps tab would then send a request every 3 seconds for each paused step, which undoes the branch's slower polling.
- Replace that list with the settled states from `util.ts`, so the page has one definition. The list also lacks `skipped`, so the Steps tab asks for each skipped step every 3 seconds for as long as it's open. I read that in the code and didn't reproduce it. It's the same on 26.1, 26.2 and `dev`.

**3. Partly deleted steps.** In `getStepStateFromJobStates`, return "deleted" if some jobs are deleted and none can still change. A failed job still wins. Changing only the Debug tab, by using `failedSubworkflowStep` for every step, is smaller, but the graph and Steps tab would still say "successful".

**Tests.** The cases for 1 and 3 fit in unit tests of the Steps tab and the composable. Give new files other names than `WorkflowInvocationSteps.test.ts` and `useInvocationGraph.test.ts`, which already exist on 26.1. For the E2E test, it would be enough to cancel from the **Steps** tab and see "paused" become "deleted" there.

</details>

<details><summary>Merging forward</summary>

Conflicts per file, from trial merges. The parent branch has some of these already:

| Merge into | Parent alone | As implemented | With the additions |
| --- | --- | --- | --- |
| `release_26.1` | 0 | 1 | 1 |
| `release_26.2` | 1 | 5 | 7 |
| `dev` | 8 | 21 | 23 |

- **26.1:** has none of the three fixes. They all merge without a conflict.
- **26.2 and `dev`:** already have the first. In `useInvocationGraph.ts`, keep their watcher and add only the "deleted" rule. The change to `WorkflowInvocationStep.vue` merges without a conflict, and is still needed there.
- **`dev`:** most of the conflicts come from `WorkflowInvocationState.vue`, whose logic moved to `useInvocationProgress.ts`. The additions don't touch that file.

</details>

### Only the Debug tab's label

As implemented, plus "deleted" for partly deleted mapped steps in the Debug tab only.

| Pros | Cons |
| --- | --- |
| <ul><li>A few lines in a file the branch already changes</li><li>Fixes the most visible contradiction</li></ul> | <ul><li>The Debug tab and the Steps tab would disagree about the same step</li><li>The Steps tab stays on "paused"</li></ul> |

### Link the step to the rerun job

When a failed job is rerun and its dependent jobs are resumed, `_remap_job_on_rerun` updates mapped steps to use the new job, but not plain ones. The step stays linked to the old, failed job, so the page goes on saying "1 failed". Not part of this branch; worth its own row.

| Pros | Cons |
| --- | --- |
| <ul><li>Rerunning the failed job is the usual way out of a paused run, and the page would then show that it worked</li><li>Plain steps would behave like mapped ones</li><li>`release_26.1`, `release_26.2` and `dev` have the same gap</li></ul> | <ul><li>A server change, in a branch that only changes the client</li><li>Changes what the run records: its reports, exports, metrics and extracted workflows would use the new job</li><li>Runs already rerun would stay wrong, unless they are migrated</li></ul> |

### Notice a rerun after the last paused job is gone

Keep polling, slowly, for runs whose jobs are all done, in case the user reruns one. Codex raised it.

| Pros | Cons |
| --- | --- |
| <ul><li>An open page would never be out of date</li></ul> | <ul><li>Every open page of a finished run would send requests for as long as it's open</li><li>For plain steps it shows nothing new until the server problem above is fixed</li><li>A reload does the same</li></ul> |

### Show Debug as soon as a job fails

Don't wait for the other jobs at all. The code review noted that this would remove the code that keeps the tab open.

| Pros | Cons |
| --- | --- |
| <ul><li>Users see failures sooner</li><li>The rule for the tab is simpler</li></ul> | <ul><li>Changes what the page does on purpose; an older unit test checks it</li><li>**Report** and **Export** still need the "settled" check</li><li>Needs John's decision</li></ul> |

### Say why jobs are paused, and offer to resume them

For example when the user is over quota. Such a run has no failed job and no Debug tab, only "1 paused" in the jobs bar.

| Pros | Cons |
| --- | --- |
| <ul><li>Would tell these users what to do next</li></ul> | <ul><li>A new feature that needs a design, not a release branch fix</li><li>The history menu can already resume paused jobs</li></ul> |

### Load metrics again after a resume

The Metrics tab loads once per run, so it misses jobs that finish later while it's open.

| Pros | Cons |
| --- | --- |
| <ul><li>The tab promises updates while the run goes on, and doesn't deliver them</li></ul> | <ul><li>True of every running job, not just resumed ones</li><li>26.2 and `dev` load metrics through the store, so the fix would have to be written twice</li><li>Opening the tab again fixes it</li></ul> |

### Narrower: leave out the last commit

Don't refresh the Debug tab while it's open.

| Pros | Cons |
| --- | --- |
| <ul><li>About 140 fewer lines, most of them tests</li></ul> | <ul><li>The tab can then be open with old job states, a problem this branch would create</li></ul> |

### Narrower: only the tabs

Leave polling at 3 seconds and the jobs bar's text as on the parent branch.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest fix for the missing tab</li><li>No choice of interval to confirm</li></ul> | <ul><li>The page keeps asking every 3 seconds without end, which the issue reports</li><li>Nothing explains why "1 of 2 jobs finished" doesn't move</li></ul> |

### Treat paused as finished everywhere

Take `paused` out of `NON_TERMINAL_STATES`. The proposal rejected this, and I agree.

| Pros | Cons |
| --- | --- |
| <ul><li>One word</li></ul> | <ul><li>Loses **Cancel** and the polling on this page</li><li>Changes the admin jobs list, job pages and everything that waits for a job</li></ul> |

## Small things left out

- **A failed request for a subworkflow's jobs** leaves old states in the Debug tab until a job changes or the tab is opened again. It needs a server error at the wrong moment.
- **The second Cancel button** in `WorkflowInvocationState.vue` can never show. It's already gone in 26.1 and later.
- **The history panel** still showed a cancelled job's dataset as paused. The open draft [#25501](https://github.com/galaxyproject/galaxy/pull/25501) changes what cancelling a run does to its datasets. I didn't check that it covers paused ones.
- **Step numbers in a subworkflow's failure message, and the gray subworkflow in the diagram,** are findings 17 and 20, with their own rows.
