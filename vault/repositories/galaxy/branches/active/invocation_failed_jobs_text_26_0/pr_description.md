Fix 🎯 #ISSUE_NUMBER - the workflow invocation page says "8 of 8 jobs complete." even when jobs failed.

(PUBLISHING_AGENT: the issue wasn't filed when this was written. Put its number above. If it's never filed, drop "Fix 🎯 #ISSUE_NUMBER - " and keep the sentence.)

A user who waits for "8 of 8 jobs complete." can go on to use the results of a run that failed. The page now says how many jobs failed, and its **Debug** tab lists the steps they failed in.

| | `release_26.0` | This PR |
|---|---|---|
| One of four jobs failed | ![The jobs bar says "4 of 4 jobs complete."](screenshots/before_progress_header.png) | ![The jobs bar says "1 failed, 4 of 4 jobs finished."](screenshots/invocation_progress_header.png) |
| A job failed in a subworkflow | ![The Debug tab lists no step](screenshots/before_debug_failed_subworkflow_crop.png) | ![The Debug tab lists "Step 3: failing_subworkflow" as failed](screenshots/invocation_debug_failed_subworkflow_crop.png) |
| Steps 2 and 5 failed, step 4 never started | ![The Debug tab lists "Step 2: first_failure" and "Step 4: second_failure"](screenshots/before_debug_step_never_started_crop.png) | ![The Debug tab lists steps 2 and 5 as failed](screenshots/invocation_debug_step_never_started_crop.png) |

In the last row, `second_failure` is step 5. `release_26.0` shows its jobs as step 4's, the step that never ran.

On a 26.2.rc1 server, a real run with two failed jobs in a subworkflow said "24 of 24 jobs complete."

***The Debug tab still appears only once no job is waiting, running or paused, as on `release_26.0`. If a failed step leaves later steps paused, the bar says so but the tab stays hidden.***

***Runs without failed or deleted jobs keep their old text, and nothing changes in how workflows run or in the API: this is client code only.***

***"Deleted" jobs get their own count, because cancelling a run deletes its unfinished jobs and those didn't fail:*** "1 failed, 2 deleted, 3 of 3 jobs finished."

<details><summary>A cancelled run with this PR</summary>

![The jobs bar says "1 failed, 2 deleted, 3 of 3 jobs finished."; the Debug tab lists one failed step, and a tool step and a subworkflow step as deleted](screenshots/invocation_debug_cancelled_run_crop.png)

One job had failed and two were running, one of them in a subworkflow, when the run was cancelled.

</details>

***This doesn't give subworkflows a state in the graph or the Steps tab. They still say "queued" there, which is 🎯 #23226.***

<details><summary>What changed in the code</summary>

- **Jobs bar:** the text comes from a new function, `jobsProgressText()`. The failure comes first because a narrow bar cuts off the end of its text, and "finished" replaces "complete" when something went wrong.
- **Subworkflows in the Debug tab:** the tab matched steps to jobs by the step's own job, which a subworkflow step doesn't have. It now requests the jobs summary of each subworkflow's invocation when it opens.
- **Steps that never started:** these have no invocation step, so finding steps by their position in the list gave later steps another step's jobs, or none. The page now finds them by `order_index`, as `dev` does since 🔀 #24307.

</details>

<details><summary>Known gaps</summary>

- The **Debug** tab stays hidden while jobs are paused, because the client counts them as running.
- If a subworkflow's jobs summary can't be loaded, the **Debug** tab leaves that step out without saying so.
- After a failed job in a subworkflow is rerun, the bar can still say "1 failed" until the page is reloaded.
- One label in `WorkflowInvocationStep.vue`, on the inputs of a subworkflow that hasn't started, is still looked up by position. Fixing it here would conflict with 26.1 and 26.2, and `dev` already has the fix.

</details>

## Merge Forward Advice

- **26.1:** merges cleanly.
- **26.2:** one small conflict in `WorkflowInvocationFeedback.vue`. Keep 26.2's two lines and change the first lookup to `findInvocationStep(Number(index))`.
- **`dev`:** five files conflict.
  - Keep `dev`'s step lookups, but also keep `findInvocationStep()` in `WorkflowInvocationFeedback.vue`, which the subworkflow part calls.
  - Call `jobsProgressText()` from `useInvocationProgress.ts`, where the text moved in 🔀 #24853.
  - ***Keep the subworkflow part of the Debug tab. `dev` doesn't have it, so resolving every conflict to `dev`'s side would lose it.***

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Review Advice</summary>

The wording is the main thing to judge: "1 failed, 8 of 8 jobs finished.", and naming deleted jobs separately. The invocation list on `dev` counts both as "failed".

Opening the **Debug** tab now sends one small request per subworkflow step. Finding steps by `order_index` searches the step list each time; with 300 steps that added at most about 50 ms to a 3-second poll, on the **Steps** tab.

</details>

## Context

Follow-up to 🔀 #24853, which gave the invocation list its "7 ok · 1 failed" counts on `dev`. The step lookups are a backport from 🔀 #24307. Alternative kept on 🌿[`invocation_failed_jobs_text_26_0_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/invocation_failed_jobs_text_26_0_alt_original_scope) - only the text of the jobs bar. Alternative kept on 🌿[`invocation_failed_jobs_text_26_0_alt_first_rescope`](https://github.com/jmchilton/galaxy/tree/invocation_failed_jobs_text_26_0_alt_first_rescope) - the text and the subworkflows in the Debug tab, without the step lookups. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope: the progress text, subworkflows in the Debug tab, and the step lookups.</summary>

- The commits are in an order that would split into three PRs: text, lookups, Debug tab.
- Left out:
  - States for subworkflows in the graph and Steps tab: that is #23226.
  - Refreshing the bar after a rerun: needs a rule for when a finished run is fetched again, and a reload fixes it.
  - Cheaper polling of large workflows: older than this branch and not about failures.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/scope_evaluation/). Run via Opus 5.6 at low effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No structural problems; one small change, applied.</summary>

- `WorkflowInvocationFeedback.vue` had two copies of the same step search. They are now one function, `findInvocationStep()`.
- Left alone: a shared lookup for all the files. The others are single lines that match `dev`, so a helper would only add merge conflicts.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/thermo_nuclear_review/). Run via Opus 5.6 at low effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>The test for steps that never started now also checks the step's state and its job.</summary>

- That test fails without the client change, at the missing second step.
- Not tested: the same one-line lookup in the graph's step details and in invocation messages. Unit tests would need mocked stores and mostly repeat the lookup.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/test_challenges_debrief/). Run via Opus 5.6 at low effort.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>Nothing to fix: the lookups add little, even with 300 steps.</summary>

- With 300 steps, each poll's graph update takes about 205 ms before and after.
- The Steps tab's lookups went from 71-101 ms to 114-123 ms, only while the run is still being scheduled.
- Opening the Debug tab sends one request of about 90 bytes per subworkflow step. Ten took 0.3 s on a development server.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/performance_challenges_debrief/). Run via Opus 5.6 at low effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three findings, all about things this PR leaves as they were.</summary>

- A paused job hides the Debug tab. True before this PR, and tracked separately.
- Jobs of a mapped step that was cancelled while they were being created aren't counted. That is in the server, and hasn't been reproduced.
- One label is still looked up by position (see "Known gaps").
- The review read the code and ran no tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>One refactoring commit comes first: it moves the progress text into a function.</summary>

- The text is unchanged in that commit, and baseline tests for it follow in the next one.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/baseline_refactor/). Run via Opus 5.6 at low effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All 9 items pass.</summary>

- [x] What does the user see when it fails? The bar says "1 failed, 8 of 8 jobs finished.", and the **Debug** tab lists the failed steps, including subworkflows.
  <details><summary>Gaps</summary>

  - If a step is paused behind the failed one, the bar names the failure but the **Debug** tab stays hidden. Release 26.0 already does this.
  - If a subworkflow's jobs summary can't be loaded, the **Debug** tab leaves that step out and shows no error. This request is new in the branch.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the text users see for given job states.
  <details><summary>Not covered by any test</summary>

  - A subworkflow step shown as "deleted" (`failedSubworkflowStep.ts`). Checked by hand in a cancelled run.
  - The new step lookups in `InvocationGraph.vue`, `WorkflowInvocationError.vue` and `useInvocationMessageStepData.ts`. The E2E test for steps that never started only uses the **Debug** tab.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, in the second commit, right after the move that makes the text testable.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Only the invocation page changes, not how workflows run.
- [x] Who hits this in practice and what is the evidence? Anyone whose run has failed jobs: a 26.2.rc1 run with two failures in a subworkflow said "24 of 24 jobs complete."
  <details><summary>Weaker evidence for the other parts</summary>

  - **Steps that never started:** reproduced only with a test workflow, where the **Debug** tab listed the wrong step. `dev` already has this fix.
  - **Deleted jobs:** shown with a test workflow that was cancelled while two jobs ran. No user reported it.

  </details>
- [x] Were simpler or existing approaches considered? Yes. Changing only the text is simpler, but wouldn't say where a subworkflow failed.
  <details><summary>Others</summary>

  - **The invocation list's "7 ok · 1 failed":** loses "8 of 8", which tells users the run is over.
  - **Counting only successful jobs, "7 of 8 jobs complete.":** looks like a run that is still going.
  - **Giving subworkflows a job state in the graph:** would fix every tab, but that is the open feature request #23226.

  </details>

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/invocation_failed_jobs_text_26_0/pr_checklist/). Run via Opus 5.6 at low effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual steps</summary>

1. Make a workflow with a subworkflow in which a tool fails, and run it.
2. Open the invocation. The jobs bar should start with "1 failed".
3. Open the **Debug** tab. It should list the subworkflow step as failed.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
