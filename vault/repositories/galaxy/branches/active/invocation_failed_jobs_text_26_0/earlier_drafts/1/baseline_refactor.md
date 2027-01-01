One refactoring commit now comes first: it moves the jobs progress text out of `WorkflowInvocationState.vue` into a function.

Run via Opus 5.6 at low effort.

## Commits

1. `5ba1d5c6456` **Move the invocation page's jobs progress text into a function.** `jobsProgressText()` in `jobsProgressText.ts` replaces the body of the `jobStatesStr` computed property. The text is the same. The old `|| 0` after `numTerminal()` is gone because that function always returns a number.
2. `a832210d131` **Baseline tests for the invocation page's jobs progress text.** Tests only. The move used to be in this commit.
3. `666e8e3e154` **Say in the invocation page's jobs progress bar how many jobs failed.** Unchanged.

The move comes before the tests because they call the new function.

Nothing in the third commit needed to move earlier. `failedCount`, `deletedCount` and the `graph` selector are new, and only that commit uses them.

## Checks

- The final tree is identical to the previous head, `e9d807a79af`.
- The unit tests in `WorkflowInvocationState/` pass at each commit (24, 26 and 29 tests).
- The branch still merges cleanly into `release_26.1` and `release_26.2`.
- The E2E test wasn't rerun, since the final code didn't change.
