# Invocation page says "8 of 8 jobs complete." when jobs failed

The jobs progress bar on the invocation page counts failed jobs as complete and never says that any failed, so its text is the same for a run that worked and a run in which every job failed.

Text shown on `dev` (83f14d24a3d) for the same job states, on the invocation page and in the expanded row of the invocation list:

| Jobs in the run | Invocation page | Invocation list |
| --- | --- | --- |
| 8 ok | `8 of 8 jobs complete.` | `8 ok` |
| 7 ok, 1 error | `8 of 8 jobs complete.` ❌ | `7 ok · 1 failed` ✅ |
| 8 error | `8 of 8 jobs complete.` ❌ | `8 failed` ✅ |
| 5 ok, 1 error, 2 paused | `6 of 8 jobs complete.` ❌ | `5 ok · 1 failed · 2 waiting` ✅ |

❌ the text doesn't mention the failure, ✅ it does.

On 26.2.rc1, a run in which two of 24 jobs failed, both in a subworkflow:

![Invocation page with "24 of 24 jobs complete." on a bar with a red end, and two red datasets in the history](https://raw.githubusercontent.com/jmchilton/galaxy-field-guides/f08ce4fc7b2cfa9a0d87f36f4460074d17328e97/runs/sample-sheet-rnaseq/2026-12-27-explore-11/24-of-24-with-two-failed-jobs.png)

There are other signs of a failure, but none of them corrects the text:

- The red part of the bar is as wide as the share of jobs that failed: one failed job in 100 colors 1% of it.
- A **Debug** tab appears, but only once no job is waiting, running or paused.
- The graph marks a failed tool step, but not a failure inside a subworkflow, as in the screenshot.
- Failed datasets are red in the history panel, if that history is the one open.

A user who waits for "8 of 8 jobs complete." can go on to use the results of a run that failed.

**To reproduce:** run a workflow whose last step fails, and open the invocation. In the run above, the heatmap2 steps failed because their table had only one gene.

<details><summary>Failing test</summary>

Add to `WorkflowInvocationState.test.ts`. It uses that file's existing `terminal-error-jobs` fixture (1 ok, 1 error):

```ts
import { useInvocationProgress } from "./useInvocationProgress";

it("says that a job failed", () => {
    setActivePinia(createTestingPinia({ createSpy: vi.fn }));
    const { jobStatesStr } = useInvocationProgress("terminal-error-jobs", invocationById["terminal-error-jobs"]);
    expect(jobStatesStr.value).toContain("1 failed");
});
```

```
AssertionError: expected '2 of 2 jobs complete.' to contain '1 failed'
```

</details>

<details><summary>Cause</summary>

`jobStatesStr` in `useInvocationProgress.ts` counts with `numTerminal`, whose `TERMINAL_STATES` include `error`, `deleted` and `failed`. The same composable already has the number of failed jobs, `stateCounts.errorCount`, but the page uses it only for the red part of the bar and to decide whether to show the **Debug** tab. On the 25.1 to 26.2 release branches, the same code is in `WorkflowInvocationState.vue`.

</details>

## Context

A follow-up to 🔀 #24853, which gave the invocation list its counts, from the same composable as the page. Related to 🔀 #24425, which documents that an invocation's `completed` state includes failed jobs, and to 🎯 #23226, which asks for the state of subworkflows in the invocation graph.

## Proposed Approach

If any job failed, say so at the start of the text, for example `1 failed, 8 of 8 jobs finished.` Keep the current text for runs without failures.

<details><summary>Approach details</summary>

- Change `jobStatesStr` only. The count is already there.
- Put the failure first. The bar can be narrow and cuts off text that doesn't fit, as it does with the steps text in the screenshot (1280 pixels wide, both side panels open).
- `errorCount` includes `deleted` jobs, so jobs deleted by cancelling a run would also be called failed. The invocation list does this already, and the bar has shown them in red since 🔀 #16365.
- Test `jobStatesStr` with no failed jobs, some failed, all failed, and a failure while other jobs still run. `test_workflow_invocation_details.py` checks for "2 of 2 jobs complete." in a run without errors, which stays as it is.

</details>

## Alternative Approaches

Show the list's breakdown (`7 ok · 1 failed`) on the page too. The two views would then agree, but the page would lose "8 of 8", which tells users that a run is over, and the note that the total can still change while steps are being scheduled.

<details><summary>Alternatives In Detail</summary>

### Alternative: Count only successful jobs as complete

<details><summary>Description</summary>

#### Details

Show `7 of 8 jobs complete.` when one of the eight failed.

#### Why the proposed approach is preferred

It looks like a run that is still going, and doesn't say that anything failed.

</details>

</details>
