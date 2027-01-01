# Debrief

**Recommendation: post.** It's a real bug in every supported release, and the fix needs a decision or two.

## Checked

- **In a browser on `dev` (83f14d24a3d).** I ran a workflow with one failed, one ok and one paused job. The server marked it `completed`. More than 40 seconds after opening the page there was no **Debug** tab, **Report** and **Export** were disabled, and Cancel and the polling spinner were still there. The same workflow without the paused job showed **Debug** and had none of the other problems.
- **In unit tests.** On `dev`, the page asked for the jobs summary 21 times in a minute, whether the invocation was `completed`, `scheduled` or `failed`. On `release_26.0`, `completed` and `failed` gave the same count and no **Debug** tab.
- **Cause.** The earlier triage had it right, except for the PR: #19305 added `paused` to the client's list, not #20624. Both are in 25.1. From reading the code, in 25.0 the list had no `paused`, so **Report** and **Export** were enabled and polling stopped. **Debug** was new in 25.1, so it has never appeared for these runs.
- **Oldest supported release:** 26.0. 25.1 has the bug too, but 25.1.0 is more than a year old (2025-12-12).
- **No duplicate or work in progress** in GitHub issues and PRs or in the vault. The open #21332 has one line on the same confusion, that paused jobs look like running ones in the progress bar; the proposal links it, and a fix here wouldn't close it. #21132 (follow-ups on the Debug tab) and #20712 (Cancel on other people's runs) are about other things.

## Two things a fix must not break

- **Cancel is useful while jobs are paused.** It deleted the paused job, the run became `cancelled`, and then **Debug** appeared. That is also today's way around the bug.
- **Polling is how the page sees a rerun.** With the page open, I reran the failed job through the API. The paused job was released and the page went to "3 of 3 jobs complete." If polling just stops, the page stays on the old state until a reload.

So "paused counts as finished" is right for the tabs, but not for Cancel, and only partly for polling.

## Order with `invocation_failed_jobs_text_26_0`

**Land that branch first, and build this fix on it**, also on `release_26.0`. The two don't need each other to work, but:

- **That branch makes the Debug tab name the right steps.** Without it, 26.0 blames the wrong step if an earlier one never started, and lists nothing for a failure inside a subworkflow. This fix would show the tab in more runs, including ones whose scheduling failed, where steps often never started.
- **Both change the same two files,** `WorkflowInvocationState.vue` and `util.ts`. The same merge forward work on `dev`, where this code moved to `useInvocationProgress.ts`, would otherwise be done twice.
- **One new case to handle here:** that branch loads the jobs of subworkflows once, when the **Debug** tab opens. Once the tab can be open while jobs are paused, those counts go stale when the user resumes them.

If that branch is held up, this fix can stand alone on `release_26.0`.

## For the implementer to decide

1. **Polling while only paused jobs are left:** slower (proposed), as now, or stop.
2. **Cancel while only paused jobs are left:** keep (proposed) or hide.
3. **Report and Export:** the proposal enables them, as for a run with failed jobs and nothing paused.

## Before filing

The two screenshots are linked from `main` of galaxy-brain, in this directory. They show up only once it's pushed, and filing moves the directory. Upload them to GitHub, or pin the links to a commit.

## Review

One round, by a fresh subagent. It reran the unit test and checked the code, the cited PRs and the screenshots. It corrected the regression claim (only part of this worked before 25.1), noted that the **Steps** tab already counts paused jobs as finished, and linked #21332. The polling interval comes from the code and the unit tests; the browser run only showed the spinner still going.
