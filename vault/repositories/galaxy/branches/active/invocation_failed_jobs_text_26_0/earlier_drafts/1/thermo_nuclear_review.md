# Code quality review

Run via Opus 5.6 at low effort.

Reviewed `109dbae361a`; the fixes are in `e9d807a79af`. No structural problems. The text belongs in its own function and file, and `WorkflowInvocationState.vue` got shorter.

**Changed**

- **Deleted jobs would have been counted wrongly after merging into 26.2.** There, and on `dev`, a job in `deleting` is no longer finished, but the branch still counted it as deleted. Cancelling a run could have read "2 deleted, 0 of 2 jobs finished." The deleted count now only uses states the release's own `ERROR_STATES` has. Nothing changes on 26.0.
- **The failed count is now the error count minus the deleted count.** It was a second filter over the same list. The two numbers in the text now always add up to the bar's red part.
- **Simpler text building.** The list of failed and deleted counts no longer mixes numbers and strings to filter out zeros, and the text is chosen in one place.

**Left alone**

- **The bar's red part still covers failed and deleted jobs together.** Splitting it means changing the shared `ProgressBar`, too much for a release fix.
- **`stateCounts` in the component counts from the same summary separately.** On `dev` that code is in `useInvocationProgress.ts`, so tidying it here would only make the conflict bigger. When merging to `dev`, that file's `jobStatesStr` should call `jobsProgressText`.

**Checks:** 29 unit tests in the directory and the type check pass. Merges cleanly into 26.1 and 26.2; I read the 26.2 result but didn't run its tests. The text on 26.0 is the same, so I didn't rerun the E2E test.
