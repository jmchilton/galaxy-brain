# Initial implementation debrief

When only paused jobs are left, the invocation page now treats the run as settled: **Debug** shows if a job failed, and **Report** and **Export** are enabled. **Cancel** stays, and the page asks for job states every 10 seconds instead of every 3.

- **Code:** `isSettled()` in `util.ts`, next to `isTerminal()`, and `invocationAndJobSettled` in `WorkflowInvocationState.vue`. `NON_TERMINAL_STATES` is unchanged. The jobs bar says how many jobs are paused ("1 failed, 1 paused, 1 of 2 jobs finished."), which came from the [review](subagents/normal_review.md). It, **Outputs** and **Metrics** also stop showing that the run is still going.
- **After a resume or a cancel:** the page goes back to every 3 seconds once it sees the change, until the jobs are done.
- **Tooltip:** if the user resumes jobs in a completed run, the disabled tabs no longer say "not currently scheduled. The current state is completed."
- **Debug tab, second commit:** it loads subworkflows' job states again when the run's jobs change, because it can now be open while that happens.
- **The graph on the Overview tab** still follows the run while jobs are paused. Its loop stops for good once it's told that the run is done.

## Tests

- **Unit:** 16 pass in `WorkflowInvocationState.test.ts`: 4 baseline tests and 2 new ones. One more in `jobsProgressText.test.ts`.
- **E2E:** a new test opens **Debug** in a run with a failed and a paused job, then cancels it. All 5 tests in the file passed under Playwright, before a last small cleanup of the polling code.
- **By hand, in a browser:** with **Debug** open, I reran a failed job inside a subworkflow. The tab went away while the jobs ran and came back when they were done.

## Found on the way

After that rerun succeeded, the page still said "1 failed". The server keeps the step linked to the old, failed job, so a reload doesn't help either. That isn't caused by this branch.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/invocation_paused_jobs_settled_26_0/differential-review/snapshots/20270101T015947Z-implementation-b14427b2f5b5.json
  implementation @ b14427b2f5b5 vs invocation_failed_jobs_text_26_0 (merge-base ae423c86e614)
  since 20270101T015811Z-implementation-82c76d0ace2b:
    commits: 1 same, 1 rebased, 1 changed, 0 new, 0 dropped
    hunks:   23 carried, 3 changed, 0 new, 3 dropped
    changed 06ad59c98522 Treat a run with only paused jobs left as settled on the invocation page (3 differing hunks)
```
