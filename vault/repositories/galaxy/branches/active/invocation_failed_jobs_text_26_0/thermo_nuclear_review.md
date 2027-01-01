Run via Opus 5.6 at low effort.

# Code quality review

Reviewed `59c7aeed60f`. No structural problems. I suggested one small change, which is now on the branch.

**Changed**

- **Use one function to find a step in `WorkflowInvocationFeedback.vue`.** The last commit left two copies of the same `order_index` search there. Only the second had a comment, and it said steps are missing when a run was cancelled. They can also be missing when an earlier step failed, as in the new test. The patch adds `findInvocationStep`, with the comment corrected, and uses it in both places. Behavior is the same.

**Left alone**

- **No shared lookup for all six files.** The other searches are single lines, and `dev` has the same ones, so a shared helper would only add merge conflicts.
- **The remaining lookup by position** (`WorkflowInvocationStep.vue:213`), as [settled before](subagents/rescope_2_review.md).
- **The shared test helper, `open_debug_tab_of_failed_run`.** It also checks the progress text, but that check is what waits for the jobs to finish on the page, so it belongs there.

**Checks on the patch:** the type check, ESLint and Prettier pass in a separate copy. The E2E tests were run on the branch afterwards; see `implementation_debrief.md`. It still merges cleanly into 26.1, and into 26.2 with only the accepted conflict. To resolve that one, keep 26.2's two lines and change the first lookup to `findInvocationStep(Number(index))`.
