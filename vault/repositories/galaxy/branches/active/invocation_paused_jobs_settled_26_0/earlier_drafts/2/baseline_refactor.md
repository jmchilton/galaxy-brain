Three commits now sit between the baseline tests and the feature. Two are new in this round: one finds a step's job states in one place, the other makes it safe to update the steps repeatedly.

Run via Opus 5.6 at low effort.

The branch's head is now `a30e1e63be2`. Its files are identical to the previous head, `ed8a012fd73`.

## New commits

Both were part of "Keep steps on the invocation page current…". They come before the two commits that change what the page does for paused jobs.

**`4e56c6ca1ee`, "Match invocation steps to their job summaries in one place".** A pure refactoring. The diagram and the **Debug** tab each had their own code to find the job states of a step. Both now use `stepJobSummaryLookup()`, copied from 26.2.

**`412e0724f15`, "Make updates of an invocation's steps safe to repeat".** It adds `rerunWhileBusy()` in `sharedPromise.ts`, with its tests, also copied from 26.2. If an update is asked for while one is running, it runs afterwards. Nothing asks for that yet at this commit; the feature does. It isn't a pure refactoring, because two things change in the diagram:

- If a workflow input can't be loaded, the other steps still update. The error is still shown.
- A step also updates when only the invocation changed, not the job states.

These two changes have no test in this commit. The tests for them are in the last commit, because they use the **Debug** tab's updates.

## From the first round

`fee4b13682f`, "Stop polling for job states once the invocation page is closed", is unchanged. It fixes a small bug that is older than this branch, and could be a PR of its own.

## What the feature commits still contain

- **"Keep steps on the invocation page current…"** is now 18 changed lines in `useInvocationGraph.ts` instead of 95: the watcher that follows the page, and the "deleted" rule.
- **Two fixes in it don't need paused jobs:** mapped steps with some deleted jobs say "deleted", and skipped jobs no longer cause endless requests. I left them there. They change behaviour, and the second uses the feature's list of unsettled states.
- **`isSettled()`, `pausedCount()` and the jobs bar's list of counts** are small, and only the feature needs them.

## What was run

- **Unit tests** in `WorkflowInvocationState`, `Workflow/Invocation` and `sharedPromise.test.ts` pass on each of the seven commits: 33, 34, 34, 40, 43, 47 and 54 tests.
- **Type check, ESLint and Prettier** pass on the two new commits. I didn't repeat them on the later ones.
- **Not run:** the E2E tests, because the final code is the same.
