Run via Opus 5.6 at low effort.

# Code quality review

The branch's approach was sound, but its polling state was kept by hand in several places. I simplified that, the **Debug** tab's refresh, and the jobs bar's text. What the page does is the same, except that the spinner stops sooner. The branch's head is now `b4fdaf8f481`.

## Changed

In `WorkflowInvocationState.vue`:

- **Polling:** whether to show the spinner, and how long to wait before the next poll, are now computed from the job states. Before, three places set a flag, and the wait depended on that flag. The two intervals are still constants at the top, so changing the slower one is a one-line edit.
- **Spinner:** it now goes away as soon as the jobs are done. It used to stay until the next poll, up to 3 seconds later.
- **Comment corrected:** it named the wrong condition for polling.

In the other files:

- **Debug tab (`WorkflowInvocationFeedback.vue`):** the parent branch's code for opening the tab is back as it was. The updates while the tab is open are two separate watchers below it. Before, one watcher did both jobs and told them apart by whether it had an earlier value.
- **Jobs bar (`jobsProgressText.ts`):** a list of failed, deleted and paused counts replaces three identical `if` blocks.
- **`util.ts`:** `isSettled()` moved next to the count functions. It's unchanged.

## Merging forward

There are fewer conflicts than before. I counted them with a trial merge into each branch:

| Conflicts in the four files | Before | Now |
| --- | --- | --- |
| `release_26.1` | 4 | 1 |
| `release_26.2` | 9 | 5 |
| `dev` | 20 | 17 |

The files are `util.ts`, `WorkflowInvocationState.vue`, `WorkflowInvocationFeedback.vue` and `WorkflowInvocationState.test.ts`. Some conflicts come from the parent branch. Three things to know when merging:

- **26.1, `WorkflowInvocationState.vue`:** the one conflict is the indented progress bar block. Keep 26.1's block and set `:loading="!invocationAndJobSettled"` on the jobs bar.
- **26.1 and later, Debug tab:** opening the tab there catches errors from `loadInvocationGraph`. The new watcher on `stepsJobsSummary` merges without a conflict, but doesn't catch them.
- **26.2 and dev, Debug tab:** the same watcher can be deleted, because `useInvocationGraph` follows the polls itself there.

## Left alone

- **The Debug tab staying open** needs a stored invocation ID. Showing the tab as soon as a job fails would remove that code, but it changes what users see while jobs run.
- **The Steps tab's refresh** belongs in `useInvocationGraph`, as 26.2 does it. It's one of the three items left for the scope evaluation.
- **The polling stays in the component.** Moving it to its own file would be cleaner, but `dev` has rewritten that code.

## What was run

- All 38 unit tests in the `WorkflowInvocationState` directory pass on the last commit, and all 36 on the one before it. I changed no tests. The baseline commit is unchanged, so I didn't run it again.
- The type check, ESLint and Prettier pass.
- **Not run:** the E2E tests. Only the spinner's timing changed, and no E2E test checks it.

<details>
<summary>Full review</summary>

Scope: `git diff ae423c86e61...3cc0e0a6a73`, before the changes above. Paths are under `client/src/components/WorkflowInvocationState/`.

**Structural**

1. **`WorkflowInvocationState.vue`: `isPolling` is derived state kept by hand.** It's set in `pollJobStatesUntilTerminal` (two places) and `scheduleJobStatesPoll`, and the poll delay is then read from it. Every value follows from `jobStatesTerminal` and `invocationAndJobSettled`. Make it and the delay computed values. *Fixed.*
2. **`WorkflowInvocationFeedback.vue`: one watcher with two modes.** `previousJobStates` being undefined means "the tab just opened, fetch everything", and otherwise "fetch only the unfinished ones". Opening and updating are different events. Keep the setup loop and add a watcher for changes. `!summary` is also unneeded there, because the store's getter fetches a missing summary itself. *Fixed.*
3. **`WorkflowInvocationFeedback.vue`: the graph watcher mixes the first load with refreshes,** which also conflicts with 26.1's error handling. Use a second watcher. *Fixed.*

**Smaller**

4. **`WorkflowInvocationState.vue`: a `watchEffect` writes a ref that the computed value it reads depends on.** It settles, but the dependency is hidden. A `watch` with an explicit source says what triggers it, and leaves the Vue import line unchanged. *Fixed.*
5. **`WorkflowInvocationState.vue`: the `unmounted` flag is declared 200 lines after the timers it guards.** *Moved next to them.* The flag itself is needed, because clearing a timer doesn't stop a request under way.
6. **`WorkflowInvocationState.vue`: the comment on `invocationAndJobSettled` says that polling uses `invocationAndJobTerminal`.** It uses `jobStatesTerminal`. *Fixed.*
7. **`jobsProgressText.ts`: a third copy of the same `if` block.** *Fixed.*
8. **`util.ts`: `isSettled` sits directly above `isTerminal`,** whose signature changed in 26.2, so the two conflict for no reason. *Moved.*

**Considered and rejected**

- **Refreshing subworkflows on every poll instead of comparing job states as JSON.** It's less code, but a run with 20 paused subworkflows would send 20 more requests every 10 seconds with nothing changed.
- **Speeding up the poll in both directions when the delay changes.** When scheduling finishes, the job states can be a few seconds old and look settled, so restarting the timer could delay noticing new jobs by up to 10 seconds. The watcher still only acts when polling speeds up.
- **`useResourceWatcher` for the polling.** Its delay depends on whether the browser tab is visible, and can't be changed while it runs.
- **Dropping the watcher and restarting the poll in `onCancel`.** It would only cover that button. The watcher also covers job states or an invocation that other code loads into the store.

**File size:** the largest file, `WorkflowInvocationState.vue`, has about 550 lines.

**Verdict:** approved after the changes.

</details>
