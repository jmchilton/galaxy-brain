One refactoring commit comes first: it moves the jobs progress text out of `WorkflowInvocationState.vue` into a function. This round found no more refactoring, and moved the step lookup fix ahead of the Debug tab change.

Run via Opus 5.6 at low effort.

## The refactoring (first round)

- `5ba1d5c6456` **Move the invocation page's jobs progress text into a function.** `jobsProgressText()` in `jobsProgressText.ts` replaces the body of the `jobStatesStr` computed property. The text is the same.
- `a832210d131` **Baseline tests for the invocation page's jobs progress text.** Tests only. They come after the move because they call the new function.

The second round only moved a test helper into the commit that first needed it.

## This round: reorder the last two commits

**Status: applied.**

"Find invocation steps by `order_index`" fixes a bug that `release_26.0` already has, so it isn't a refactoring. It should still come before the Debug tab commit:

- The Debug tab commit adds its own lookup by `order_index`, and the next commit rewrites it into `findInvocationStep()`. In the new order, the Debug tab commit just calls that function.
- The fix doesn't depend on the Debug tab commit.

It stays after the progress text change, because its E2E test checks the new text. The whole commit moves; nothing in it is worth splitting out.

| Order | Commit | Before | After |
|---|---|---|---|
| 4 | Find invocation steps by `order_index` | `b35ff73088b` (last) | `30d64461145` |
| 5 | List subworkflow steps in the Debug tab | `e60860e11bf` | `ae423c86e61` |

The shared test helper `open_debug_tab_of_failed_run` moves with the fix, which is now its first user. Commit messages are unchanged.

## Checks

- The reordered branch's final tree is identical to `b35ff73088b`.
- It merges cleanly into `release_26.1`, and into `release_26.2` with only the accepted conflict.
- The two Python files pass `ruff` and `black` at the reordered fourth commit.
- No tests were run on the reordered fourth commit alone. The final code is the same, so nothing needs rerunning for the branch as a whole.
