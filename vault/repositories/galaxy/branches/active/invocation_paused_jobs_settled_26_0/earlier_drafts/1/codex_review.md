# Codex review

Run via gpt-6.2-sol at high effort.

Codex reported seven problems. I checked each against the code, fixed the two that this branch causes, and left three for the scope evaluation.

**Fixed:**

- **A report being written was lost when the user cancelled or resumed jobs.** The **Debug** tab closed for a moment, and its form came back empty. Before this branch, the tab never showed while jobs could still change. Now it stays once it has been available, as long as the run has failed jobs.
- **Two polls could overlap after a resume,** and leave the tab with old step states. A poll that is under way now schedules the next one itself.

**Left for the scope evaluation,** because the code is older than this branch:

- **The Steps tab doesn't update its step headers** while it's open. That is true of every run on 26.0, and fixed in 26.2 by #24138.
- **An opened step can keep listing a job as paused** after the job was deleted or has finished.
- **A mapped step with some successful and some deleted jobs says "successful"** in the Debug tab, under "Steps with Errors". Cancelling a run with paused jobs leads to this.

**Not acted on:**

- **A rerun isn't noticed once no paused jobs are left.** The page stops polling when every job is done, as it always has. Following finished runs for good would be a different feature.
- **One failed request for a subworkflow's jobs leaves its old states in the Debug tab** until another job changes or the tab is opened again. That needs a server error at the wrong moment.

<details><summary>Review</summary>

Codex read the 11 changed files at `2d22fa6dbb4` and the code around them. It couldn't run any tests. The order is its own.

1. **P1, certain. Cancelling or resuming a job clears the open Debug report draft** (`WorkflowInvocationState.vue:508`). The Debug route destroys `WorkflowInvocationFeedback` whenever `canSubmitFeedback` becomes false, and `EmailReportForm` keeps the draft in the component.
2. **P1, certain. The Steps tab keeps showing paused after jobs finish** (`WorkflowInvocationSteps.vue:47`). It loads the graph only when the workflow ID changes. Watching the summaries in `useInvocationGraph` would cover both views.
3. **P1, certain. Expanded Debug steps can keep listing cancelled jobs as paused** (`WorkflowInvocationStep.vue:110`). The Jobs panel reads a cached step response, and `stepIsTerminal` stops fetching it once all its jobs are paused or finished.
4. **P1, certain. The page misses a remapped rerun after the last paused job is gone** (`WorkflowInvocationState.vue:269`). Once the cached state is terminal, polling stops.
5. **P2, likely. A resume can overlap polls and leave Debug with an outdated step summary** (`WorkflowInvocationState.vue:238`). If the watcher's timer fires while a poll waits for its step summary, both polls share that older response, and polling can stop there.
6. **P2, certain. A failed subworkflow summary refresh can hide a deleted step** (`WorkflowInvocationFeedback.vue:37`). The child summaries are only fetched again when the parent's counts change.
7. **P2, certain. Debug labels a mapped step with deleted jobs as successful** (`WorkflowInvocationFeedback.vue:109`). Only subworkflow steps get the failed-or-deleted header.

</details>
