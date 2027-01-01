# Code quality review, third round

Run via Opus 5.6 at low effort.

The diagram's own timer is gone, the polling of opened steps is simpler, and the rule for a step's state stays in its own function. The branch's head is now `6b7c4016aa0`; before this round it was `fd077299fa8`. The browser tests haven't run on this code yet.

## The three questions

- **Can the diagram's own 3-second timer go? Yes, it's gone.** The diagram already follows the page's polls.
  - **First load:** unchanged. The Overview tab only shows the diagram once the workflow and the job states are there, so neither can arrive too late.
  - **Errors:** a diagram that failed to load is tried again when the page has new data. This is 26.2's code, with its test.
  - **One difference:** if an input can't be loaded after the diagram is already shown, the diagram stays. Before, an error replaced it. The error now goes to the browser's console, and the page tries again at its next poll. 26.2 does the same.
- **Is moving `getStepStateFromJobStates` worth the merge conflict? Yes, but it moved again.** The branch changes the rule itself, so this function conflicts wherever it is. Directly below the two lists of states it reads, the file has as many conflicts as with the function left inside. At the end of the file, it had one more. Its tests stay at 23 lines and need no workflow or server.
- **Is the loading in `WorkflowInvocationStep.vue` as simple as it can be? No, and it's simpler now.** `useIntervalFn`, from a library Galaxy already uses, replaces the timer, the `unmounted` flag and the cleanup code. Polling starts when an open step has unfinished jobs, and stops when it doesn't or is closed.
  - **Both watchers stay.** One polls unfinished jobs. The other loads finished or paused ones once more when the page's job states differ. Merged, they could poll forever: the page stops polling first, so its numbers can stay behind.
  - **`stepDetails` stays empty while the step is closed.** Reading the details is what requests them.
  - **One difference:** the 3 seconds now count from the start of a request, not from its answer. A step still never has two requests under way.

## Also changed

- **`invocationAndJobTerminal` is no longer passed down** to the Overview tab and the diagram. Only the timer used it.
- **`WorkflowInvocationState.test.ts`** read that value from the page's HTML. It now checks for the **Cancel** button, as 26.2 does.

John's three open choices are unchanged.

## Merging forward

Conflicts from trial merges, before and after this round:

| | `release_26.1` | `release_26.2` | `dev` |
| --- | --- | --- | --- |
| `useInvocationGraph.ts` | 4, now 4 | 9, now 8 | 9, now 8 |
| `WorkflowInvocationStep.vue` | 1, now 2 | 1, now 2 | 1, now 2 |
| `InvocationGraph.vue` | 0, now 0 | 0, now 0 | 1, now 2 |
| `InvocationGraph.test.ts` | new file | 0, now 4 | 0, now 6 |
| `WorkflowInvocationState.test.ts` | 0, now 0 | 3, now 4 | 6, now 7 |
| `WorkflowInvocationState.vue` | 1, now 1 | 1, now 1 | 9, now 10 |
| `WorkflowInvocationOverview.vue` | 0, now 0 | 0, now 0 | 0, now 1 |

- **For the timer, keep the later version:** `InvocationGraph.vue`, its test and `WorkflowInvocationOverview.vue` on 26.2 and `dev`. 26.1 still has the timer and loses it with this branch.
- **`useInvocationGraph.ts`:** delete the function inside `useInvocationGraph` and keep this branch's. If both stay, the page uses the old one while the unit tests check the new one.
- **`WorkflowInvocationStep.vue`:** all three later releases still have the old polling. Use this branch's.

## What was run

- **Unit tests:** all 67 pass in the `WorkflowInvocationState` and `Workflow/Invocation` folders, `useInvocationGraph` and `sharedPromise`. They also pass on four of the earlier rewritten commits. I didn't run "Treat a run with only paused jobs left as settled…" or "Keep subworkflow steps current…" on their own.
- **Broken on purpose:** the tests fail if a closed or finished step keeps polling, if a removed step does, if a reopened step waits 3 seconds, and if a failed diagram isn't tried again.
- **Type check, ESLint and Prettier** pass.
- **Not run:** browser tests, which the coordinator runs on the final code. No unit test shows the real diagram following a poll: the test of `InvocationGraph.vue` replaces the code that does it, and that code is tested through the **Debug** tab.

<details>
<summary>Full review</summary>

Scope: `git diff ae423c86e61...fd077299fa8`.

**Structural**

1. **`InvocationGraph.vue`: two things update the same graph,** the watcher in `useInvocationGraph` and a timer. With paused jobs, the timer also ignored the page's slower polling. *Timer removed, in a commit of its own.*
2. **`WorkflowInvocationStep.vue`: hand-written polling.** A recursive timeout, a flag for unmounting, and a `clearTimeout` against a second loop. *Replaced with `useIntervalFn`.* The store already shares a request that is under way.

**Smaller**

3. **`getStepStateFromJobStates` was 285 lines away from the lists it reads.** *Moved next to them.*
4. **A prop passed through two components for the timer.** *Removed.*

**Considered and rejected**

- **Dropping the step's timer too,** and loading details only when the page's job states change. Steps without job states, such as subworkflows, would stop updating, and so would jobs that are being deleted after the page stops polling.
- **`useIntervalFn` in `WorkflowInvocationState.vue`.** Its delay changes, and the composable would then poll at once when the page slows down. `dev` has also rewritten that code.
- **Retrying a failed input once per poll instead of twice.** While the diagram shows an error, the watcher and the retry both ask. The timer did that too, and so does 26.2.

**File size:** the largest component, `WorkflowInvocationState.vue`, has 551 lines.

**Verdict:** approved after the changes.

</details>
