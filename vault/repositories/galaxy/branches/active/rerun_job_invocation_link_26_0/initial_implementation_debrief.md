# Initial implementation debrief

When a failed job of a plain workflow step is rerun with **Resume dependencies from this job?**, the run now follows the rerun as soon as it's submitted, as mapped-over steps already do.

- **Code:** three lines in `_remap_job_on_rerun` give the step the new job. `WorkflowInvocation.replace_datasets` then puts the new datasets in place of the failed ones in the whole run: step outputs, run outputs, and the recorded inputs of subworkflows.
- **Subworkflows:** the gap in the prepared issue was real. The test finds eight places where a run names the failed dataset two levels down in a subworkflow, and all of them now follow the rerun.
- **Base:** `release_26.0`. The remap code for plain steps is the same up to `dev`.

## Tests

Run with CI's strict check for datasets without a history.

- **New API tests (3):** a rerun that fails and is itself rerun, a failed step two subworkflows deep, and a step scheduled after the rerun, behind a pause. All three fail without the fix, each at the assert for the new dataset or job.
- **Baseline API test (1):** a rerun by another user is refused and the run stays the same. It passes with and without the fix.
- **Existing tests:** the 5 for resuming workflows pass.
- **Permissions, by a throwaway test:** the new dataset keeps the permissions it gets as the output of the rerun. With a private input, another user who can open the run gets a 403 for it.

## Left open

- **Rerun form for a failed last step**, and **🎯 #19918** (the rerun's output is hidden): for the scope evaluation. I found no open work on #19918.
- **The failed job is no longer shown in the run.** That's the proposed design, and a question for John.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/rerun_job_invocation_link_26_0/differential-review/snapshots/20270101T154626Z-implementation-c4300498a9ec.json
  implementation @ c4300498a9ec vs origin/release_26.0 (merge-base 6cb0ce242775)
  first snapshot: 3 commits, 3 files, 6 hunks
```
