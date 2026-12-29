Run via Fable 5.2 (claude-fable-5-2) at low effort.

## Coordinator top-line

The review passed the swap fix and asked for small cleanups. Acted on: the comment on `onSwap` is shorter, which also puts the component back under 1000 lines (999).

Hashes below are from before the three commits were rebuilt; they are now `463ea263bf2`, `3152c491cc3`, `7865c5175d8`, plus `597ff8d53f7`.

Not acted on:

- **S2, read `context` as a prop of the grid stub.** That changes two existing tests that read it from `$attrs`. Left for `dev` (F4).
- **S3 and S4, shared setup helpers** in the unit and Selenium tests. They mean editing existing tests on a release branch.
- **F1-F7** are follow-ups for `dev`. F5 was half done: the forward and reverse names got `data-description` attributes, but the swap button kept its icon-class selector because an attribute there conflicts on merge forward.

Reviewed `6ee1a24ff3b`, `9f094a12b7c` and `ad78f4c2be4` on top of the five earlier commits, by reading `git show` and the surrounding files. Read-only: no tests, type checks or builds were run, so nothing below is confirmed by execution.

## Verdict

The fix is the right shape for a release branch: one function, no new branches in other flows, no new abstraction, and it restores the invariant every lookup relies on (`row.id == pairedRowId(row.datasets.forward.id)`). One presumptive blocker under this review's rules: the fix takes the component from 991 to 1002 lines (S1). The rest are small test cleanups. No security findings.

## Should change in this branch

**S1 (medium). `client/src/components/Collections/PairedOrUnpairedListCollectionCreator.vue` crosses 1000 lines (991 on `origin/release_26.2`, 1002 now).**
The fix adds 11 net lines; five are the doc comment and four are the not-found guard.
Consequence: the file passes the size line this review treats as a blocker, and on a release branch the real remedy (decomposing it, F1) is not wanted.
Suggested change: get the 2+ lines back inside `onSwap` rather than restructure. Either is enough:
- Shorten the comment to two lines ("Replaces the row rather than swapping in place: the row id is built from the forward dataset, and AG Grid redraws on a new id and `datasets` value.").
- Drop the separate `rowId` local: `const index = rowData.value.findIndex((row) => row.id == pairedRowId(pair.forward.id));`.

If the coordinator would rather not shape code to a line count, say so in the debrief and rely on F1; the 2-line overshoot is not itself a design problem.

**S2 (low). `PairedOrUnpairedListCollectionCreator.test.ts:106-109`, `gridContext` adds a third copy of the `vm.$attrs as unknown as { context }` cast.**
Lines 150 and 172 (already on 26.2) inline the same expression with their own ad-hoc context types.
Consequence: three places to fix if the stub or the context changes, and three casts hiding one fact: the stub does not declare `context`.
Suggested change: add `"context"` to the stub's `props` (line 28) and have `gridContext` return `wrapper.findComponent({ name: "AgGridVue" }).props("context")`, as `gridRows` already does for `rowData`. The cast goes away. Pointing lines 150 and 172 at the helper is optional here, since it edits tests the branch did not add; otherwise F4.

**S3 (low). `PairedOrUnpairedListCollectionCreator.test.ts:270-348`, six tests open with the same four lines (two fake datasets, `mountCreator`, `swapOnlyPair`).**
Consequence: about 20 lines of setup to read past; the datasets `a` and `b` are only needed again in one test (`setProps({ initialElements: [b] })`).
Suggested change: a `mountSwappedPair()` helper returning `{ wrapper, a, b }`, used by the five post-swap tests. Optional; the older tests in the file repeat their setup the same way.

**S4 (low). `lib/galaxy_test/selenium/test_collection_builders.py:153-161` repeats the first seven lines of `test_build_paired_list_manual_matched` (lines 126-132), with the names as variables in one and literals in the other.**
Consequence: two copies of "upload two files whose names don't match, open the builder, pair rows 0 and 1".
Suggested change: leave as is unless a third test needs it. A helper would have to edit the existing test, which is more churn than the duplication costs on a release branch. Listed so the choice is explicit.

Looked at and would leave alone:

- `if (!row) return;` in `onSwap`. A silent no-op, but `onRemove` treats a missing row the same way, and a stale renderer value is the only way to reach it.
- `_refresh()` after the splice. Redundant with ag-grid-vue3's deep watch, but every other mutator calls it.
- `{ ...row, datasets: swapped, id: ... }` rather than `pairedRow(swapped)`. Correct: `pairedRow` would reset `identifier`, `outerIdentifier` and `status`.
- Local `Pair` / `GridRow` / `GridContext` types in the test. `RowT` is not exported; exporting it for a test is not worth it here.
- `wrapper.vm as unknown as { attemptCreate }` (test line 276). `attemptCreate` is in `defineExpose`, so this is the public surface; the cast is the usual vue-test-utils cost.
- `gridRows(wrapper)[0]!.identifier = "renamed"` mutates the row in place. That is how AG Grid's cell editor writes it.
- `_assert_pair_in_row` with `@retry_assertion_during_transitions`, and the plural `dataset_names` selector with `.all()`. Both follow existing patterns in the Selenium suite.
- The assertion on `not.toBe(before.datasets)`. Implementation-shaped, but it is the only redraw signal a stubbed grid gives, and the Selenium test covers the real thing.

## Follow-up for dev

**F1 (medium). Decompose `PairedOrUnpairedListCollectionCreator.vue` (988 lines on dev, about 999 after this merges forward).**
The row model is a self-contained unit inside the component: `RowT`, `rowData`, the id helpers, `pairedRow` / `unpairedRow`, `onPair`, `onUnpair`, `onRemove`, `onSwap`, `reconcileWithInitialElements`, `addNewElementsToRowData`, `checkForDuplicates`. Moving it to a composable (say `usePairedRows`) would put the component near 600 lines and let these tests call the row functions directly instead of reaching through a stubbed grid's `context`.

**F2 (medium). The row id is derived from mutable state, which is what made this bug possible.**
`pairedRowId(forward.id)` changes when the pair is swapped, and `onRemove`, `onUnpair` and `reconcileWithInitialElements` all find a row by rebuilding its id from a `datasets` value. Two cleaner shapes:
- Pass the row (or `params.data.id`) from the cell renderers to the context callbacks instead of `params.value`, so no caller rebuilds an id. `onRemove`'s `"forward" in item` branch then only decides what to discard.
- Or make the pair id independent of direction (both dataset ids, ordered), so a swap is not an identity change and only needs a cell refresh.

Either removes the invariant the fix has to maintain by hand. Not for 26.2: it changes the id contract existing tests pin.

**F3 (low). Two ways to find a row by id.** `onSwap` uses `findIndex`; `onRemove` (line ~818) uses a `forEach` that keeps the last match. One `rowIndex(id)` helper would serve both, or F2 removes the need.

**F4 (low). Test file: the inline `$attrs` casts at lines 150 and 172 should use `gridContext`** once S2 lands, and the per-test dataset setup could share a helper (S3).

**F5 (low). `navigation.yml:645` `swap_button` selects `.paired-action-icon.fa-undo`, the icon glyph inside the button.**
Same debt as `link_button` / `unlink_button` (B4 in the earlier review), now three selectors. `faUndo` is an odd icon for "swap" and likely to change, which would break the selector without any behavior change. Give the three `GButton`s a `data-description` and select on that. Not for this branch: the component file is a byte-identical cherry-pick.

**F6 (low). `updatePairNames` compares against a name guessed from the current direction**, so toggling "remove extensions" after a swap can skip that pair's identifier. Behavior predates the fix; already noted in the normal review.

**F7 (low). Selenium: a shared "manually pair two unmatched uploads" helper** for `test_build_paired_list_manual_matched` and `test_build_paired_list_swapped` (S4).
