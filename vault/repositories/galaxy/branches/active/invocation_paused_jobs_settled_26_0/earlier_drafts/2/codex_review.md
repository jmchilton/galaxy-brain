# Codex review, second round

Run via gpt-6.2-sol at high effort.

Codex reported five problems. I checked each against the code. **None needed a fix here:** four need an unusual sequence of events or are older than the branch, and the fifth, a duplicated lookup, went to the structural review.

**Not acted on:**

- **A report draft is lost when a rerun removes the last failed job.** True. **Debug** is then no longer available, because the run has nothing left to report. The draft is kept in the cases round 1 fixed: when other jobs are resumed or cancelled.
- **A rerun isn't noticed once no paused jobs are left.** True, and reported in round 1. The page stops asking when every job is done, as it always has. Following finished runs for good would be a different feature. A reload shows the rerun.
- **A subworkflow's change can be missed while the Debug tab's first request for it is under way.** True, but the change must arrive within that one request. Opening the tab again fixes it.
- **An opened mapped step keeps listing the old job when the rerun fails too, between two polls.** True. The page compares how many jobs are in each state, and those numbers are then the same. Closing and opening the page fixes it. Comparing job ids would need another request per step or a server change.

**Passed on:**

- **The Debug tab has its own code to match a step with its job states,** which `useInvocationGraph.ts` now also has. The structural review decides whether to share it.

<details><summary>Review</summary>

Codex read the 14 changed files at `c3dca971abf` and the code around them. It read them on GitHub, because its local sandbox didn't start, so it ran no tests. The order is its own.

1. **P1, certain. Rerunning the last failed job can discard an open Debug report draft** (`WorkflowInvocationState.vue:167`). `canSubmitFeedback` still needs a failed job. When the last error disappears, the `v-if` at line 521 removes the component that holds the draft.
2. **P1, certain. Job polling never restarts for a rerun after the last paused job clears** (`WorkflowInvocationState.vue:289`). The polling callback stops once the cached summary is terminal.
3. **P2, certain. A parent poll can lose a subworkflow refresh while its initial request is pending** (`WorkflowInvocationFeedback.vue:80`). The watcher skips subworkflows without a summary, and doesn't run again when the older answer arrives.
4. **P2, certain. An expanded step can keep showing the old job after a rerun** (`WorkflowInvocationStep.vue:135`). The check compares job state counts, and a remapped rerun can change a job's id while the counts end up the same.
5. **P3, certain. Debug repeats the step lookup that the graph now indexes** (`useInvocationGraph.ts:103`). With 1,000 steps, each poll repeats about a million comparisons.

</details>
