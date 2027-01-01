# Test challenges debrief

Run via Opus 5.6 at low effort.

**Restructured:** the progress text is now a function, `jobsProgressText(summary, schedulingTerminal)`, in its own file in `WorkflowInvocationState/`. Its tests pass plain job counts. The earlier tests mounted the whole page with mocked stores, a stubbed slot and three extra invocation fixtures. `WorkflowInvocationState.test.ts` is unchanged from `release_26.0` again.

**Commits:** the "Baseline tests" commit now also moves the text into the function, wording unchanged. That isn't tests only, but without it the new tests would fail on a missing function instead of on the text.

| Unit test | Outcome |
| --- | --- |
| Finished count while jobs run | Kept, baseline |
| Total can change until scheduled | Kept, baseline |
| All jobs complete | Dropped, `test_job_details` (E2E) covers it |
| Failures after all jobs finished | Dropped, the extended E2E test covers it |
| Failures while others run | Kept |
| Failed and deleted together | Kept |
| Only deleted jobs | Added, the usual result of cancelling a run |

The three tests for the new text fail on the baseline commit at their own assertions.

**E2E:** `test_invocation_step_jobs_with_failed_jobs` checks the text on the real page, using the existing populator and selector. I didn't add one for a cancelled run: it needs jobs cancelled mid-run, and only the counts differ from the failed case.

**Results:** all 29 unit tests in `WorkflowInvocationState/` pass, and so do both E2E tests in the file, under Playwright.

**Merging:** still clean into 26.1 and 26.2. The conflict on `dev` is now only in `WorkflowInvocationState.vue`; there, `useInvocationProgress.ts` has to call the function.
