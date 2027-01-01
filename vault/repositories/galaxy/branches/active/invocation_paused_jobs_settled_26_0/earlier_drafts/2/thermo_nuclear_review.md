# Code quality review, second round

Run via Opus 5.6 at low effort.

The branch had built its own version of something Galaxy already has. In 26.2, the invocation page's steps follow its job states too, with two small helpers for the parts that were duplicated or custom here. I replaced this branch's versions with those helpers. The branch's head is now `ed8a012fd73`.

What users see is the same, with one improvement: if one of the workflow's inputs can't be loaded, the other steps still update.

## The three questions

- **Could the Debug tab share the code that matches steps with their job states?** Yes. 26.2 has a function for it, `stepJobSummaryLookup`, which both the steps and the **Debug** tab now use. The tab no longer searches the whole list for every step.
- **Was `requestInputOnce` at the right layer?** No, so it's gone. The problem wasn't the repeated request, but two updates of the steps running at once. 26.2's `rerunWhileBusy` runs one at a time, and once more if something changed meanwhile. That also avoids repeated requests.
- **Was `nestedJobStates` too complicated?** Yes. It rebuilt the same matching with text keys. It's now a short filter: the job states that belong to none of the run's own steps. It's called `subworkflowStepsJobsSummary`. The watcher stays, because without it each poll would ask about every unfinished subworkflow.

## Also changed

- **An input that can't be loaded** no longer stops the steps after it from updating. This comes from 26.2 too. The page tries that input again at each poll.
- **`WorkflowInvocationStep.vue`:** the job states that an opened step waits for are now a named list, instead of being put together for every job.

## Merging forward

Conflicts in each file, from a trial merge:

| | `release_26.1` | `release_26.2` | `dev` |
| --- | --- | --- | --- |
| `useInvocationGraph.ts`, before | 1 | 8 | 8 |
| `useInvocationGraph.ts`, now | 2 | 4 | 3 |
| `WorkflowInvocationFeedback.vue`, before | 1 | 2 | 3 |
| `WorkflowInvocationFeedback.vue`, now | 1 | 2 | 4 |
| `sharedPromise.ts` and its test, now | 3 | 3 | 2 |

- **`sharedPromise.ts` and its test are new here but exist in later releases.** 26.1 has two other helpers in them: keep those and add `rerunWhileBusy`. On 26.2 and `dev`, keep their version.
- **`useInvocationGraph.ts`:** on 26.2 and `dev`, keep their version and add only the "deleted" rule in `getStepStateFromJobStates`. They find a run's step by its place in the list, which is wrong when an earlier step never started. This branch uses the step's number, so keep that line too.

## Left alone

- **The Debug tab staying open** still needs a stored invocation ID. Without it, resuming a job would throw away a report the user is writing.
- **Polling stays in `WorkflowInvocationState.vue`,** because `dev` has rewritten that code.
- **The three choices John hasn't confirmed** are unchanged.

## What was run

- **Unit tests:** all 54 in the `WorkflowInvocationState` and `Workflow/Invocation` folders and for `sharedPromise.ts` pass. The commit before the last passes its own 47.
- **New tests:** one for an input that can't be loaded, and 26.2's six for `rerunWhileBusy`. The first fails without the change. The test for a slow input fails without `rerunWhileBusy`; the last round said it might no longer catch anything.
- **Type check, ESLint and Prettier** pass.
- **Browser tests:** both tests for paused jobs pass under Playwright with the final code, on the first run.
- **Not run:** the file's other four browser tests, Selenium, and the baseline commit, which is unchanged.

<details>
<summary>Full review</summary>

Scope: `git diff ae423c86e61...c3dca971abf`, before the changes above.

**Structural**

1. **`useInvocationGraph.ts`: overlapping updates.** The watcher could start `updateSteps` while another call waited for an input. Two workarounds followed: always reading the latest summaries, and `requestInputOnce` with its map and cast. Run updates one at a time instead. *Fixed with `rerunWhileBusy`.*
2. **The same match written three times:** `findStepSummary` in the composable, and `stepsWithErrors` and `nestedJobStates` in the Debug tab. *Fixed with `stepJobSummaryLookup`.* It's a plain function, not part of what the composable returns, because it needs none of the composable's state.
3. **`useInvocationGraph.ts`: one failed input stops the loop,** so later steps miss every update. That mattered less when the steps were only read once. *Fixed.*

**Smaller**

4. **`WorkflowInvocationStep.vue`: a list built inside a loop over jobs,** with its reason in the middle of a condition. *Fixed.*
5. **`WorkflowInvocationFeedback.vue`: `findInvocationStep` searches the list for each step.** *Replaced with a map.*

**Considered and rejected**

- **`useKeyedCache` or the dataset store for inputs.** `useKeyedCache` does share requests, but it stores errors instead of throwing them, and the graph shows them. There's also no such store for collections.
- **26.1's `dedupeInFlight`.** It does exactly what `requestInputOnce` did, but the updates would still overlap.
- **Copying all of `sharedPromise.ts`.** Two of its three helpers would be unused in 26.0.
- **Asking about every subworkflow when one changes.** It would remove a condition, but finished subworkflows would be asked about at each poll while resumed jobs run.

**File size:** the largest file, `WorkflowInvocationState.vue`, has 552 lines.

**Verdict:** approved after the changes.

</details>
