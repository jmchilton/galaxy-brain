# E2E test polish debrief, third round

Run via Opus 5.6 at low effort.

The two browser tests for paused jobs needed no changes. **All six tests in their file passed under Playwright** with the code at `1b9342d753a`, but not in one run, because the machine ran out of memory twice.

## What was run

| Test | Passed in |
|---|---|
| `test_debug_tab_lists_subworkflow_with_failed_job` | second run |
| `test_debug_tab_lists_failed_steps_after_step_never_started` | second run |
| `test_failed_run_with_paused_job` | second run |
| `test_job_details` | third run |
| `test_resumed_paused_job` | third run |
| `test_invocation_step_jobs_with_failed_jobs` | third run |

1. **First run:** two tests ended in an error and the third hung. Swap was full and the load was about 69.
2. **Second run:** `test_job_details` ended in an error, three tests passed, and the run was stopped because memory was low.
3. **Third run,** by the coordinator on a quieter machine: the three tests without a pass. All passed.

**The error in `test_job_details` isn't explained.** pytest prints the reason at the end of a run, and both runs were cut off before that. It was the first test each time, right after the servers started, on an overloaded machine. It passed in the third run, also as the first test.

Selenium wasn't run in this step. It follows once the code is final.

## What I checked in the tests

- **Opening a step:** every test that opens a step waits for its contents with the normal timeout, so loading the details later needs no change.
- **Selectors:** the two tests take all of theirs from `navigation.yml`.
- **Sleeps:** the two tests have none. `test_job_details` has one before a screenshot. It's older than the branch, and I left it.
- **Shared code:** both tests open the run through the same helper.
- **Screenshots:** both tests take them at each stage.
- **Page attributes and client code:** the `data-step-state` attribute from the second round is enough.

One weak spot remains, from the parent branch: when the page first opens, the jobs progress text is retried for only about a second, so a very slow server could fail it.
