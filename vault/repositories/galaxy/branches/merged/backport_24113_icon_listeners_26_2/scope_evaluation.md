Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

## Coordinator top-line

Keep the scope; no re-scope followed. Left for John: whether to send the `onSwap` fix to `release_26.1` as its own PR, and whether the "second workbook keeps the first mapping" bug deserves a fix.

**Recommendation: keep the scope as it stands.** The backport of #24113 plus the swap fix is the right size for one `release_26.2` PR. Swap was the one repaired control that looked broken on its first click, and it is now fixed and covered in a browser. The remaining neighbours are either reachable on 26.2 today without this branch, unconfirmed, or need a design decision, so they belong in their own fixes. One thing is for John to decide and does not change this branch: the row id half of the swap bug is reachable on `release_26.1`, `release_26.0` and `release_25.1`, so a small port of the fix to an older branch is worth a separate PR.

This is the second evaluation. It used git, `gh` and file reading only. Nothing was run, so every statement about behavior on 26.1 comes from reading.

## Possible Decompositions

The branch is 375 added and 34 removed lines in 17 files; 114 of the added lines are outside test files. These are ways it could split; none is recommended here.

1. **One PR (as implemented).** Eight commits on `release_26.2`: four cherry-picks, the workbook icon test, the swap baseline test, the swap fix, the Selenium test.
2. **Backport, then swap fix, both on 26.2.**
   - PR A: the five commits on `backport_24113_icon_listeners_26_2_alt_original_scope`. A pure backport. Swap is clickable and broken until B lands.
   - PR B: `6ee1a24ff3b`, `9f094a12b7c`, `ad78f4c2be4`. The Selenium test needs A, because the swap icon does nothing on 26.2 without it.
3. **Swap fix on an older branch, backport on 26.2.**
   - PR A, on `release_26.1` or older: the `onSwap` hunk and its unit tests, reworked for that branch.
   - PR B, on `release_26.2`: the pure backport plus the Selenium swap test.
   - Order matters. The Selenium test can't ride with A: merged forward to 26.2 before B lands, it would click a dead icon and fail. If B lands first, swap is clickable and broken on 26.2 until A merges forward.
4. **As implemented, plus a later port.** This PR as is on 26.2, then a 26.1 PR with the same `onSwap` hunk and unit tests. The `.vue` hunk is identical on both sides, so it merges forward without a conflict; the test file would conflict.

## Scopes Considered

### 1. As implemented: backport of #24113 plus the swap fix

Four unchanged cherry-picks, the workbook icon test, and a fix that makes Swap in the paired list builder replace the row so it redraws and so Unpair and Remove still find it, with unit tests and one Selenium test.

| Pros | Cons |
| --- | --- |
| <ul><li>Every control the backport repairs now does something sensible on first use.</li><li>The swap fix can only be seen in a browser on 26.2 with the backport under it, so the two belong together there.</li><li>The original scope is kept as an alt branch if a pure backport is wanted.</li><li>The fix merges into `dev` without a conflict in either file.</li></ul> | <ul><li>The PR is no longer a pure backport; commits 6-8 are new code that `dev` doesn't have.</li><li>26.1 and older keep the row id half of the bug.</li><li>Three older bugs behind the workbook icon stay (scope 2).</li></ul> |

### 2. Expand: the three bugs behind the workbook upload icon

Fix, in this PR, the workbook with no data rows that leaves the rule builder blank, the second upload that keeps the first mapping, and the rejected drop that leaves the icon highlighted. **Out.**

| Pros | Cons |
| --- | --- |
| <ul><li>Each fix is small: `hasData` already exists in `fetchWorkbooks.ts` and has no caller; the highlight is one line in `useWorkbooks.ts`; the mapping needs a `key` on `RuleCollectionBuilder`.</li><li>`BuildFileSetWizard.vue` is a file the branch touches.</li><li>The stale mapping gives a wrong import silently, and on 26.2 only the repaired header icon reaches it.</li></ul> | <ul><li>Two of the three are reachable on 26.2 today without this branch (details), so the backport doesn't expose them.</li><li>Only the blank rule builder was seen in a browser; the other two were read, not run.</li><li>All three are reachable on 26.1, where the icon has always worked, so policy points them at an older branch than this one.</li><li>The PR would cover three topics: icon listeners, the paired list builder and the workbook wizard.</li></ul> |

<details>

- **No data rows.** `handleWorkbook` in `BuildFileSetWizard.vue` serves both the header icon and the `upload-workbook` wizard step, and both end in `handleUploadedData` with no `hasData` check. The step's own upload works on 26.2 today.
- **Rejected drop.** `handleDrop` lives in `useWorkbookDropHandling`, which `CardUploadWorkbook.vue`, `SampleSheetWizard.vue` and `SampleSheetGrid.vue` also use. Those dropzones are not FontAwesome icons and work on 26.2 today.
- **Stale mapping.** `RuleCollectionBuilder` is behind a `v-else-if`, so going back and forward in the wizard remounts it. Only an upload from the header while on the rule builder step keeps the old instance. This is the one that this branch newly exposes on 26.2, and the one to pick if John wants a single further expansion. It should be reproduced in a browser first.
- `useWorkbooks.ts` differs from 26.1 by three lines and `fetchWorkbooks.ts` not at all; `BuildFileSetWizard.vue` and `RuleCollectionBuilder.vue` differ more (38 and 119 lines).

</details>

### 3. Expand: the two low notes from the re-scope review

Make Swap keep a manual row drag order, and make the remove-extensions toggle rename a swapped pair. **Out.**

| Pros | Cons |
| --- | --- |
| <ul><li>Both are in the builder the branch now changes.</li></ul> | <ul><li>Drag order is lost by Unpair, Remove, Pair and an identifier edit too. The grid has `rowDrag` with no `onRowDragEnd`, so fixing it means syncing drags into `rowData` for every action, a change of its own.</li><li>The toggle compares the identifier with a name guessed from the current direction. Whether a swapped pair should be renamed is a design question, and the behavior is the same as before the fix.</li><li>Neither was seen in a browser.</li></ul> |

### 4. Retarget: the swap fix on `release_26.1` or older

Move commits 6-8 to the oldest supported branch that has the bug and leave the pure backport on 26.2. **Not for this branch; worth a separate small PR.**

| Pros | Cons |
| --- | --- |
| <ul><li>The swap icon is clickable on 26.1, and `onSwap` is the same in-place exchange on 26.1, 26.0 and 25.1.</li><li>The fix is ten lines and simple, which by John's preference pushes toward an older branch.</li><li>The backport PR would go back to being a pure backport.</li></ul> | <ul><li>The no-redraw half is probably 26.2-only (details), so the older branches would get half the fix's purpose and a different test story.</li><li>Cherry-picking onto 26.1 conflicts in both test files; only the `.vue` hunk and `navigation.yml` apply cleanly. Nothing has been run on Vue 2.</li><li>The Selenium test can't go with it (decomposition 3).</li><li>On 26.2, swap would be clickable and broken between the two merges.</li></ul> |

<details>

Is the bug reachable on 26.1?

- `origin/release_26.1:client/src/components/Collections/common/PairedDatasetCellComponent.vue` has `<FontAwesomeIcon ... @click="onSwap" />`. 26.1 pins Vue 2.7.16 and `@fortawesome/vue-fontawesome` ^2.0.9. That version's `FontAwesomeIcon` is a functional component that passes the rest of its `data`, `on` included, to the `svg` (`index.es.js` line 298-306, read in another worktree's `node_modules`). So the click reaches `onSwap`.
- `onRemove` on 26.1 looks the row up with `pairedRowId(item.forward.id)`, and `pairedRow` sets the id from the forward dataset at creation. After a swap the two differ, so Remove finds nothing and Unpair adds two rows while the pair stays. Same as 26.2.
- 26.0 and 25.1 use `item.forward.id` without the `pair:` prefix; the mismatch is the same.
- Redraw: on Vue 2 the pair object is made reactive in place and the cell renderer reads `params.value.forward.name` from that same object, so the row most likely does redraw after a swap. On 26.2 `ag-grid-vue3` hands the grid raw objects, which is why nothing redrew. I did not confirm this on 26.1.
- No issue or PR about swap in the paired list builder turned up in a `gh` search.
- I did not check whether 25.1 is still inside the one-year support window.

Cherry-pick simulation onto `origin/release_26.1` with `git merge-tree`: `6ee1a24ff3b` conflicts in `PairedOrUnpairedListCollectionCreator.test.ts`; `9f094a12b7c` conflicts in the same test file and applies cleanly to the `.vue`; `ad78f4c2be4` conflicts in `test_collection_builders.py` and applies cleanly to `navigation.yml`.

</details>

### 5. Contract: back to the pure backport

Drop commits 6-8 and ship `backport_24113_icon_listeners_26_2_alt_original_scope`. **Out.**

| Pros | Cons |
| --- | --- |
| <ul><li>Matches upstream commit for commit, as agreed on #24113.</li></ul> | <ul><li>John chose on 2026-12-27 to fix swap here.</li><li>Ships a newly clickable button that shows no change and breaks Unpair and Remove.</li></ul> |
