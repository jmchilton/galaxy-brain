# Review of galaxyproject/galaxy#25258

Profile: `_shared/reviewers/default.md`. Model: Claude Opus 5.5. Effort: medium. Reviewed commit: `c44f6e8617d396251937d5656636d24ba48cec43` (diff against `8906fc17bd4`).

**Verdict:** right approach, small and well tested. No P1. Two P2s, both reproduced in throwaway Vitests: the import's job poll never stops once the user leaves the form (now the intended flow), and a failed import on a *required* input shows another collection as selected.

## Findings

### P2 1: The import job is polled forever once the run form is left

`useJobWatcher` (`client/src/composables/fetch.ts`) stops polling only from a component-scoped `watch(job)`. Unmounting stops that watch, but `useResourceWatcher`'s timer and `visibilitychange` listener are not scoped. The page then requests the full job every 3 s until reload, even after the job is done.

The gap predates the PR, but the PR makes submitting mid-import the normal path, so ordinary use now triggers it.

Evidence: mounted the wizard, started an import (job `running`), unmounted, switched the job to `ok`. Ten more polls in ten 3 s intervals.

Suggested fix: smallest is `dispose` from `useResourceWatcher` in `onScopeDispose`. Reusing existing code is better: `useJobDetails(jobId)` without `poll: false` already polls to a terminal state and cleans up, and could replace the hand-rolled watcher (it polls every 1 s and stops on non-retryable errors). Test: unmount mid-import, assert no further job requests.

### P2 2: After a failed import, a required input shows a different collection as selected

`handleFailedData` (`FormData.vue`) emits `null`, but for a single required input the `currentValue` getter falls back to the first option. With another sample sheet in the history:

1. Immediately, the field shows that other sheet while the form value is `null`.
2. When `props.options` next changes (search, load more), the existing watcher emits the other sheet as the value.

The user can end up with a missing input despite a visible selection, or run the workflow on the wrong sheet. Required is the default for workflow inputs; the new test only covers `optional: true`.

Evidence: the new `FormData` test with `optional: false`. After the failure the field reads `5: hdcaName5` with emitted value `null`; after an options update the emitted value is `hdca5`.

Suggested fix: after removing the kept option, at minimum emit the same value the field displays. Safer is to leave the input visibly empty until the user picks, or restore the previous selection. Extend the test to a required input.

### P3 1: A failed history refresh can discard the import monitor

Monitoring lives in the wizard, which `CollectionCreatorIndex` replaces with an alert when `historyItemsError` is set. History datasets are refetched on each history update, so one failed refetch during an import destroys the wizard, and a later failure never emits `failed-collection`. From reading, not reproduced. Optional: show that alert without unmounting the sample sheet creator, which does not use the fetched items.

## Checked, no finding

- **Earlier reviews:** retry errors are reset; `fetchFailed` excludes `jobRequestError`; alerts clear on retry; the `FormData` test goes through the tabs. A cancelled import (`deleted`) counts as failed.
- **#25256:** selecting the importing collection mounts `FormDataSampleSheetSummary`, which handles `populated_state: "new"` and hides for a failed collection. By reading, it refreshes when a history update replaces the cached detail.
- **#25247:** changes earlier wizard steps; no overlap with fetch handling.
- **Merge of `SampleSheetWizard.test.ts`:** all tests from both sides kept, no assertions weakened. The shared mount helper now uses `stubActions: false` for the pairing tests too. `FETCH_TARGET` in the hoisted mock is only read on click, so it is safe.
- **Tests:** `SampleSheetWizard.test.ts` and the `FormData` directory pass (5 files, 107 tests). API and Selenium tests not run.

Pre-existing, not a finding: `fetchDatasetsToResponse` ignores the POST's `error`, so a rejected fetch surfaces as a `TypeError` message.
