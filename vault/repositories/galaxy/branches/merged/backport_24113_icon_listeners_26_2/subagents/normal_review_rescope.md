# Normal review of the swap fix (re-scope)

Run via Fable 5.2 at default effort.

The review found no blocking or medium findings and endorsed replacing the row over the alternatives. I acted on one point: the unit tests stub the grid and cannot see a redraw, so I added a Selenium test, `test_build_paired_list_swapped`, that swaps, splits, re-pairs and creates. It fails with the fix reverted and passes with it.

Reviewed: `6ee1a24ff3b` (baseline test) and `9f094a12b7c` (fix). The Selenium test came after and was not part of this review. The commits were later rebuilt as `463ea263bf2` (baseline), `3152c491cc3` (fix) and `7865c5175d8` (Selenium test).

## Not acted on

- **Swap resets a manual row drag order.** The grid uses managed row drag with no `onRowDragEnd`, so a drag never reaches `rowData`, and any `setRowData` puts rows back. Unpair, Remove, Pair and an identifier edit already do the same. Out of scope; a possible follow-up.
- **Remove-extensions toggle can skip a swapped pair's identifier.** `updatePairNames` guesses the name from the current direction, so after a swap the "unchanged" comparison can fail. The old in-place swap behaved the same.
- **Move "keeps an edited list identifier" into the baseline commit.** It passes before the fix too. Left with the fix because it guards the fix's choice not to rebuild the row with `pairedRow()`.
- **In-progress identifier edit then Swap.** Not tried in a browser. From reading, the mousedown commits the edit before the click.

## Details

### Is the fix correct and complete

- The fix restores `row.id == pairedRowId(row.datasets.forward.id)`, which every lookup relies on: `onRemove`, through it `onUnpair`, `CellDiscardComponent.onRemove`, and `reconcileWithInitialElements`.
- `knownRowIds`, `discardedIds` and `userUnpairedIds` key on dataset ids and add both sides, so direction does not matter to them.
- `onPair` only touches `single:` rows.
- `pairedListIdentifiers`, `updatePairNames` and `checkForDuplicates` read `rowData` fresh on each call.
- Nothing depends on in-place mutation any more. `currentSummary.pairs` is no longer mutated by a swap, but it is only read for its length.
- `identifier`, `outerIdentifier` and `status` are carried by the spread, so a "duplicate" status survives.

### Reactivity and AG Grid

- `ag-grid-vue3` deep-watches `rowData` and hands the grid raw objects. The old in-place swap reached the grid with the same object under the same id, so nothing redrew.
- `_refresh()` is redundant with the deep watcher but matches every other mutator in the file.
- Selection is not enabled.
- Alternatives: `pairedRow(swapped)` would reset the identifier and status; a direction-independent id would change the id contract existing tests pin; mutating in place and reassigning `row.id` leaves the old `datasets` object shared with the renderer.

### Row id collision

None possible: each dataset sits in at most one row, `single:` is a separate namespace, and the splice is atomic.

### Tests

- The baseline test passes before the fix and pins the created collection's direction.
- "unpairs", "removes" and "splits" exercise one invariant through three callers; each fails before the fix.
- "shows a swapped pair as a new grid row" asserts object identity, which is implementation-shaped but the most the stubbed grid allows.
- No need for `list:paired_or_unpaired`, nested or duplicate-status cases: `onSwap` has no branch on them.

### dev

`onSwap` on `dev` is the identical in-place swap. `git merge-tree` merges both files into `dev` without conflict.
