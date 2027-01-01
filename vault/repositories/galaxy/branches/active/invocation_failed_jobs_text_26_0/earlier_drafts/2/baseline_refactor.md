One refactoring commit comes first: it moves the jobs progress text out of `WorkflowInvocationState.vue` into a function. The Debug tab change, added since, needed no refactoring of the base branch.

Run via Opus 5.6 at low effort.

## Commits

1. `5ba1d5c6456` **Move the invocation page's jobs progress text into a function.** `jobsProgressText()` in `jobsProgressText.ts` replaces the body of the `jobStatesStr` computed property. The text is the same. This was split out in the first round.
2. `a832210d131` **Baseline tests for the invocation page's jobs progress text.** Tests only. They come after the move because they call the new function.
3. `9997b5ba48b` **Say in the invocation page's jobs progress bar how many jobs failed.** Rewritten this round (was `666e8e3e154`).
4. `51c2913a7fa` **List subworkflow steps with failed jobs in the invocation page's Debug tab.** Rewritten this round (was `3d06bdd47be`).

## This round

- **Moved one test helper earlier.** The third commit defined `assert_progress_jobs_note_is` inside a test, and the fourth turned it into a method so a second test could use it. It's now a method from the third commit on, so the fourth no longer edits the existing test.
- **Left the rest of the Debug tab commit alone.** It adds a branch for subworkflow steps, two functions only that branch uses, and "or deleted" in the tab's text. None of that rearranges existing code.

## Checks

- The final tree is identical to the previous head, `3d06bdd47be`.
- The third commit's test file passes `ruff` and `black`.
- The branch still merges cleanly into `release_26.1` and `release_26.2`.
- No tests were rerun: the final code didn't change, and the third commit differs only in that test file.
