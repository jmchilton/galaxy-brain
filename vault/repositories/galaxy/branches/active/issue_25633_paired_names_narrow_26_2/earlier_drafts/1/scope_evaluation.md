Run via Fable 5.2 (claude-fable-5-2).

**Expand, modestly.** Give the three other grids that fit their columns once (`FetchGrid`, `SampleSheetGrid`, `DisplayCollectionAsSheet`) the same flexed columns, through a shared default in `useAgGrid`. They leave the same empty space after a side panel closes, which is the third point of the issue and was raised by the normal review here and by two reviews on #25617's branch. It was left out there only because a refit discards widths the user dragged, and `flex` doesn't. It is a few lines per grid, but none of it has been tried in a browser. Everything else on the branch is the right size, and the branch is also sound without this change. The `.fasta` identifier is a real bug in other code and should be its own issue.

| Item | Verdict | Main reason |
| --- | --- | --- |
| Everything on the branch now | Keep | Fixes all three points of the issue, with browser tests for each. |
| Flex in the other fit-once grids | Add | Same cause, same few lines, and it removes the builder's do-nothing sizing function. |
| Discard and Status in view at 400 px | Leave out, John's call | Both alternatives cost name width or change the builder at every width. |
| Pure-move refactor | Keep | Stands alone in its own commit and merges cleanly into `dev`. |
| Copying #25617's constant | Keep | Stacking on a `release_26.0` branch isn't possible, and waiting ties a 26.2 fix to it. |
| Panel close in the two screenshot tests | Keep | The screenshots are better with whole names; the swap test covers the narrow layout. |
| `.fasta` list identifier | Separate issue | Name guessing in `pairing.ts`, unrelated to layout, and present on older releases. |
| Back to the refit design | Leave out | More code of our own, and all three Codex defects were in it. |

## Possible Decompositions

The branch's own three commits add 310 lines and remove 151. Without the 116 moved lines and the tests, the client change is about 45 added and 40 removed.

**By commit, three PRs**

1. **Baseline cell tests** (656786e3c15): 32 lines in `PairedDatasetCellComponent.test.ts`. Passes on `release_26.2` alone, so it could also join the parent branch's test-only PR.
2. **Move the identifier builders** (cd9ec190da1): `pairedOrUnpairedRows.ts`, no behavior change. Independent of 1 and 3.
3. **The fix** (de2328ced87): needs 1, and needs the parent branch for the swap test's clipping assertion.

Order: parent branch, 1, 2, 3. 2 can land at any point or go to `dev` alone.

**By behavior, the fix in two**

1. **Names in view**: minimum widths, per-line ellipsis and tooltips, and the swap test without its panel close. This is the issue's first two points and touches the builder, the cell and their tests only.
2. **Columns follow the grid's width**: `flex`, the removed redraw in `CollectionCreatorIndex.vue` and `FormDataWorkflowRunTabs.vue`, the grid selectors and the two width tests. The recommended expansion would go here, or follow as a third PR.

Order: 1, 2. With 1 alone the columns are still fitted once, so the minimum widths apply but closing a panel leaves empty space.

**With the parent**

The parent branch is test-only and unmerged. One PR for both avoids a stacked PR; two PRs keep the test fix reviewable without the layout change.

## Scope: as implemented

The paired builder's columns get minimum widths (330 px for a pair, 125 px for identifiers, 65 px for Discard and Status) and AG Grid `flex`, the pair cell gets a per-line ellipsis and tooltips, and the workflow run form's forced redraw is removed.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers all three points of the issue: names in view, a sign that text is cut, and columns that use new space.</li><li>Uses the grid's own feature, so `useAgGrid` gains only a constant.</li><li>Removes a commented hack from the workflow run form.</li><li>No conflicts with `dev`.</li></ul> | <ul><li>Three other grids still fit once.</li><li>The builder passes `useAgGrid` a function that does nothing, to switch off the default fit.</li><li>At 400 px Discard and Status are out of view.</li><li>Touches two workflow run form files in a fix for a builder.</li></ul> |

## Scope: flex in the other fit-once grids (recommended)

`useAgGrid` exports the column defaults (`flex: 1` and the minimum width) and stops fitting by default. `FetchGrid`, `SampleSheetGrid`, `DisplayCollectionAsSheet` and the paired builder use them.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the empty space after a panel closes in the landing page table, the sample sheet editor and the sample sheet display.</li><li>`SampleSheetGrid`'s columns change while it is open; flexed columns share the width again without a refit.</li><li>The shared default replaces `useAgGrid(() => {})` in the builder.</li><li>Meets the objection in #25617's scope evaluation: a dragged column keeps its width.</li></ul> | <ul><li>Not tried in a browser on any of the three screens.</li><li>Adds the 125 px minimum to those grids on 26.2 before #25617's branch brings it from 26.0. Those three files already conflict in that merge.</li><li>Changes three screens the issue doesn't name, on a release branch.</li></ul> |

<details><summary>Details</summary>

**Change**

- `useAgGrid.ts`: export something like `FITTED_COLUMN_DEFAULTS = { flex: 1, minWidth: READABLE_COLUMN_MIN_WIDTH }`. The default `resize` must no longer call `sizeColumnsToFit`, which clears every column's `flex`.
- The three grids and the builder spread it into `defaultColDef`. None of the three gives a column a fixed `width`, so no column needs `flex: 0`.
- `RuleGrid` stays as it is. It sizes columns to their content with `autoSizeAllColumns`, already watches its own size, and its columns can't be dragged.

**Check**

- Each screen beside an open side panel, after the panel closes, and after dragging a column.
- `SampleSheetGrid` after adding a column, and a sheet with enough columns to scroll.
- The sample sheet E2E tests. #25617's review notes that Selenium doesn't see headers or cells scrolled out of view.

**If the minimum width is unwelcome here**

`flex: 1` alone gives the three grids today's widths plus following the grid, and leaves the minimum to #25617's branch.

</details>

## Scope: keep Discard and Status in view at 400 px

Either pin Discard and Status to the right edge, or make the pair cell more compact so the columns need less than 400 px.

| Pros | Cons |
| --- | --- |
| <ul><li>Discard is how a dataset is removed, and Status says why Create is refused. Neither should need a scroll.</li><li>A future E2E test with a panel open could reach those cells; AG Grid doesn't render columns out of view.</li></ul> | <ul><li>Pinned, the two take 130 px and leave about 270 px for the rest. The pair cell's controls and labels take about 200 px, so each name would show about 70 px before scrolling, and List Identifier none.</li><li>A compact cell changes the builder at every width, and smaller buttons are harder to hit. That is a design choice, not a fix.</li><li>The issue proposed the scroll, and it applies only to paired types beside an open panel. Flat lists (380 px) fit.</li></ul> |

The 270 and 70 px figures are calculated from the measured cell, not tried.

## Scope: drop the pure-move refactor

Contract by leaving out cd9ec190da1, which moves the identifier builders and row types to `pairedOrUnpairedRows.ts`.

| Pros | Cons |
| --- | --- |
| <ul><li>A `release_26.2` fix without 116 moved lines to read.</li><li>The move has nothing to do with the bug.</li></ul> | <ul><li>The component goes back over 1,000 lines.</li><li>The functions only read rows and the collection type, so a module is the right place for them.</li><li>The moved region is the same on `dev`, and the trial merge is clean.</li><li>It is its own commit, so it can be split off at any time.</li></ul> |

The moved functions are now easy to unit test and have no unit tests; the `list_of_lists` and paired E2E tests cover them.

## Scope: the overlap with #25617's branch

This branch copies `READABLE_COLUMN_MIN_WIDTH`, its comment and three `minWidth` lines from `issue_25617_sample_sheet_narrow_26_0`. The alternatives are to wait for that branch to merge forward, or to use plain numbers here.

| Pros of keeping the copy | Cons |
| --- | --- |
| <ul><li>That branch targets `release_26.0`, where the pair cell differs, so this one can't be stacked on it.</li><li>Neither fix waits for the other.</li><li>Identical text means the constant itself doesn't conflict.</li></ul> | <ul><li>The merge forward isn't conflict-free in the builder: the `flex` lines sit next to the copied ones, and the `useAgGrid()` call differs. Take this branch's side for all of them.</li><li>If #25617's branch changes the number, two places change.</li></ul> |

A trial merge of that branch into this head conflicts in eight files. The same eight conflict when it is merged into this branch's parent, so this branch adds no file to the list, only hunks in `PairedOrUnpairedListCollectionCreator.vue`.

## Scope: stop closing the Upload panel in the two screenshot tests

`test_build_paired_list_auto_matched` and `test_build_paired_list_manual_matched` still call `upload_activity_close()`, added by the parent branch.

| Pros of removing it | Cons |
| --- | --- |
| <ul><li>Removes the last of the workaround.</li><li>Auto-paired rows would be tested in the narrow layout too.</li></ul> | <ul><li>Their screenshots would show cut names and no Discard or Status column.</li><li>Auto-paired rows use the same cell as hand-made ones, which `test_build_paired_list_swapped` covers narrow.</li><li>The lines are the parent branch's, and their comment ("so the screenshot shows the pair's names") is still true of whole names.</li></ul> |

## Scope: the `.fasta` list identifier

A hand-made pair of `thisdoesnotmatch.fasta` and `becausethenamesarentalike.fasta` gets the identifier `.fasta` with "Remove file extensions?" on.

| Pros of fixing it here | Cons |
| --- | --- |
| <ul><li>It shows in this branch's own screenshots.</li><li>It ends up as the element identifier of the collection, so it is worse than a layout problem.</li></ul> | <ul><li>It is in `pairing.ts`, which this branch doesn't touch, and has nothing to do with widths.</li><li>The same code is on older releases, so the fix would target an older branch than this one.</li><li>What the name should be instead needs a decision.</li></ul> |

<details><summary>Cause, read from code and not run</summary>

`_guessNameForPair` takes the names' common start plus common end, here `.fasta`. It strips an extension only when the last dot is past the first character (`lastDotIndex > 0`), so a result that is nothing but an extension is kept. With `>= 0` the result would be empty and fall back to `<forward>_and_<reverse>`, which keeps both extensions; whether that or something shorter is wanted is the decision. `pairing.test.ts` has no case for names with nothing in common but the extension.

</details>

Queue it per `GX_QUEUING_ISSUE_CREATION.md`.

## Scope: back to the refit design

Contract to alt `issue_25633_paired_names_narrow_26_2_alt_refit_on_resize`: refit with our own listeners in `useAgGrid`, and keep the workflow run form's redraw.

| Pros | Cons |
| --- | --- |
| <ul><li>Leaves `CollectionCreatorIndex.vue` and `FormDataWorkflowRunTabs.vue` untouched.</li><li>Codex reviewed it; it has not reviewed the flex design.</li></ul> | <ul><li>About 50 more lines, with an option, two listeners and a flag in a shared composable.</li><li>All three defects Codex found were in that logic.</li><li>After one drag, all fitting stops. With `flex` the other columns keep following the grid.</li><li>Extending it to the other grids would bring back the objection from #25617.</li></ul> |
