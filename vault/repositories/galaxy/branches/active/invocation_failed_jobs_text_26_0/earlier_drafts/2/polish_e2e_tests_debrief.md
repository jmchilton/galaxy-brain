Run via Opus 5.6 at low effort.

No changes: the new Debug tab test and the extended failed-jobs test already follow our E2E conventions.

- **Selectors and waits:** both use only `navigation.yml` targets and have no sleeps. The [first pass](earlier_drafts/1/polish_e2e_tests_debrief.md)'s wait for the graph is still there.
- **Shared code:** the retrying check of the progress text is used by both tests and is already one method, `assert_progress_jobs_note_is`.
- **"failed" on the listed step:** read without a retry, which is fine. From the code, the step and its "failed" label appear in the same render.
- **DOM:** no new attributes needed. The step's existing `data-step` is enough to find it.
- **Screenshots:** I looked at the latest two. The Debug tab one shows only "Step 3: failing_subworkflow", in red as "failed". The overview one shows the graph and "1 failed, 4 of 4 jobs finished."
- **Remaining weak spot:** the check that the working subworkflow isn't listed can still pass before its summary loads, as the [test challenges debrief](test_challenges_debrief.md) says. The page shows nothing to wait for, and I didn't think adding a marker only for this was worth it.

I didn't rerun the tests, since nothing changed. Both passed under Playwright in the previous step; neither has been run under Selenium in this round.
