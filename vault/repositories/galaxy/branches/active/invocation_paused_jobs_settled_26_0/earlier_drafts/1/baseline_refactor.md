One commit now sits between the baseline tests and the feature. It tidies how the invocation page polls for job states, and fixes a small bug there that is older than this branch.

Run via Opus 5.6 at low effort.

The branch's head is now `b0f818a487f`. Its files are identical to the previous head, `b4fdaf8f481`.

## The new commit

`dfbfc73495f`, "Stop polling for job states once the invocation page is closed", changes `WorkflowInvocationState.vue` and adds one unit test.

- **The bug:** if the user closed the page during a request, that request still scheduled the next poll. Polling then went on in the background until the jobs were done.
- **The refactoring:** one function, `scheduleJobStatesPoll()`, now schedules the next poll. Whether the page is polling is computed from the job states, where it used to be a flag set in two places.
- **Not a pure refactoring:** besides the bug fix, the "Polling for updates" spinner goes away as soon as the jobs are done. It used to stay for up to 3 more seconds.

The feature commit after it is now `5319eeae895`. In the polling code, it only adds the slower interval for paused jobs and the switch back to the faster one.

The commit works without the feature, so it could be a PR of its own.

## Left in the feature commit

- **The jobs bar's list of counts (`jobsProgressText.ts`):** it replaces two `if` blocks so that a third count fits. It's about 10 lines, too small for its own commit.
- **`isSettled()` and `pausedCount()` in `util.ts`:** these are new, and only the feature uses them.

The **Debug** tab commit has nothing to move. It only adds watchers.

## What was run

- The unit tests in the `WorkflowInvocationState` directory pass on each of the four commits: 32, 33, 36 and 38 tests.
- The new commit's test fails without its change to the component.
- The type check, ESLint and Prettier pass on the new commit. I didn't repeat them on the later commits, whose files haven't changed.
- **Not run:** the E2E tests, because the final code is the same.
