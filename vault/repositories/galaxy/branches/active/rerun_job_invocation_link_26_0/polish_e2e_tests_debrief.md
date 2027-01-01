# Polish E2E tests debrief

**The browser test for replacing a failed last step no longer reads the page too early, its screenshots are right, and it passes under Playwright and Selenium.**

Run via Opus 5.6 at high effort.

## Changed

- **Job state:** the test read the job table before its rows had loaded, and failed in one run. It now waits for the state itself, with a new target in `navigation.yml`, `invocations.step_job_information_state`.
- **Jobs bar:** the page can first say that there is no summary of the jobs yet. The check is repeated until the text is right.
- **Switches in screenshots:** they take 0.15 s to slide, so the pictures showed the old position next to the new label. The switch itself works. `_toggle_boolean` now waits until nothing moves. This also fixes the pictures of `test_workflow_rerun_preserves_false_boolean_parameter`.
- **Existing helpers** instead of a script for the click and `.text` on elements.

There are no sleeps or raw selectors in the new test. It takes three screenshots: the form, the history and the step of the run. The client needed no changes.

## Good to know

`_wait_on_custom` differs between the backends: Selenium waits while the function returns something false, Playwright only while it returns `None`. With `False`, Playwright doesn't wait at all. The test returns `None`, with a comment. Making the two the same would be a separate change.

## Runs

`test_replace_failed_last_step_of_workflow_run` and `test_workflow_rerun_preserves_false_boolean_parameter` pass under both backends, and I looked at the screenshots. The other two tests in the file weren't run.
