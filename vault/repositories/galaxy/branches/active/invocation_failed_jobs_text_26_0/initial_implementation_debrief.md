# Initial implementation debrief

The jobs progress bar on the invocation page now names failed and deleted jobs: "1 failed, 2 deleted, 8 of 8 jobs finished." Without either, it still reads "8 of 8 jobs complete."

- **Code:** `jobStatesStr` in `WorkflowInvocationState.vue`, with `failedCount` and `deletedCount` in `util.ts`.
- **Tests:** a "Baseline tests" commit pins the old text for runs without failures. The change adds three unit tests and extends the Selenium test for a run with a failed job, with a new screenshot.
- **Results:** 16 unit tests pass. The Selenium test passed under Playwright on the version before deleted jobs were split out.
- **Base:** `release_26.0`. Merges cleanly into 26.1 and 26.2. On `dev`, the text is in `useInvocationProgress.ts`, so it has to be moved there by hand.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/invocation_failed_jobs_text_26_0/differential-review/snapshots/20261231T223902Z-implementation-a3c8e1d70d4b.json
  implementation @ a3c8e1d70d4b vs origin/release_26.0 (merge-base cbdbf29e0cb3)
  first snapshot: 2 commits, 4 files, 13 hunks
```
