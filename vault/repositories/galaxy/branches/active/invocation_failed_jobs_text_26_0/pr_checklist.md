Run via Opus 5.6 at low effort.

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
