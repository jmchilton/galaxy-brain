# Debrief

## Checked

- **Real, on `dev` at 83f14d24a3d.** Mounting the invocation page and the list's row summary with the same job states gave the texts in the proposal's table. The proposal's test fails as printed (1 failed, the file's 21 others pass). The browser evidence is from 26.2.rc1, not `dev`; see [raw.md](raw.md).
- **Old.** `release_24.1` already counts this way, in `WorkflowInvocationOverview.vue`. 25.1, 26.0, 26.1 and 26.2 have the same line in `WorkflowInvocationState.vue`; on `dev` it moved to `useInvocationProgress.ts` with #24853. So a fix on a release branch conflicts with the merge forward to `dev`, and has to be moved by hand.
- **No duplicate or work in progress** in GitHub issues and PRs or in the vault. #24853 fixed the same thing for the list only. #23226 (subworkflow states in the graph) and #21132 (follow-ups on the Debug tab) are related, not the same. The open #25471 also edits `WorkflowInvocationState.vue`, but not this text.

## Corrections to the finding

- The text leaves out failures in every run, not only when one of the last steps failed. If later steps are paused, it reads "6 of 8 jobs complete" for 5 ok, 1 failed and 2 paused.
- "Failed" is in the accessible name of the red segment in every run, but its value is 0 without failures. Not a problem worth raising.

## The Debug tab is a separate problem, left out

The finding also asks to show **Debug** when the only jobs left are paused. The tab is hidden for a different reason, and it's one of several symptoms. The client lists `paused` in `NON_TERMINAL_STATES` (`client/src/api/jobs.ts`, since #20624 in 25.1), so it takes a run with paused jobs as still running. The server takes paused jobs as settled and marks such an invocation `completed` (26.0 and later).

In the unit test, a `completed` invocation with 5 ok, 1 error and 2 paused jobs:

- had no **Debug** tab
- still had the **Cancel Workflow** button
- still asked for the jobs summary 21 times in a minute, with no end

By reading the code, **Report** and **Export** also stay disabled (`invocationStateSuccess`).

A fix has to decide whether paused jobs count as finished on this page, and must keep updating the page after a user resumes them. `NON_TERMINAL_STATES` has other users (admin jobs list, job waiting, the stop button), so it can't just be dropped from there. That deserves its own record. It isn't written yet.

## Review

One round, by a fresh subagent. It reran both tests and found no duplicate. It corrected what else on the page shows a failure (the Debug tab, failed steps in the graph), added the table row with paused jobs, and added the screenshot. The image is served from the field guides repository; upload it to GitHub when filing if that's preferred. The proposed wording hasn't been tried in a browser.

## For the implementer

- Wording, and what to call `deleted` jobs. The list already calls them failed, and #16365 made them red in the bar.
- Target branch. It's a text change to a bug that is years old, so either `dev` or the oldest supported release is defensible.
