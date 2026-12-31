Run via Claude Fable 5.2 at default effort.

# Thermo-nuclear code quality review

Second strict review, of the re-scoped diff `ee5ddeca065..23e6f3803da`. I acted on three of its eight findings: the E2E width helper's bare 3-tuple and the two test-private helpers built around it, the duplicated icon-column settings in the builder, and the four copies of the dataset element in the moved identifier builders. The largest remaining finding, that `useAgGrid` still carries a sizing argument only the rule builder uses, can't be fixed without a merge conflict with `dev`.

## Not acted on

- **`useAgGrid(sizeColumns?)` and `resizeOnNextTick` now serve `RuleGrid.vue` alone** (finding 1). The clean version takes no argument and leaves the sizing to `RuleGrid.vue`. That means editing the two lines of `RuleGrid.vue` directly above a block `dev` adds, which conflicts. Worth doing on `dev` after the merge forward.
- **`READABLE_COLUMN_MIN_WIDTH` is exported and used only in its own file** (finding 5). The constant and its comment are a word-for-word copy from `issue_25617_sample_sheet_narrow_26_0`, so the merge forward resolves to one text.
- **`FetchGrid.vue` spreads `FLEXED_COLUMN_DEFAULTS` first, the other three grids last** (finding 6). `dev` adds `minWidth: 100` and a comment at the end of that object; a line added there conflicts. After the merge forward `dev`'s `minWidth: 100` wins over 125 in this grid, and that line and its comment should go.
- **Three E2E tests repeat "fill, close the tool panel, fill wider"** (finding 7). Three lines each, and the workflow run test differs in its first step. A helper would hide what each test does.
- **`as object` cast on `importOriginal()` in the creator test** (finding 8). Declined in the first review too; half the client's tests do the same.

## Details

### What I changed

| Finding | Change | Commit it landed in |
| --- | --- | --- |
| 2 | `ag_grid_widths` returns an `AgGridWidths` named tuple; `_builder_columns_and_grid_width` and `_assert_builder_column_width_kept` are gone from `test_collection_builders.py`. | `3e5393e823e`, `f8cc6419c18` |
| 3 | `ICON_COLUMN` holds the Discard and Status columns' shared settings. | `3e5393e823e` |
| 4 | `datasetElement` and `newCollection` in `pairedOrUnpairedRows.ts`, with tests pinned first. | `b99d58784ac`, `3610d1d1025` |

`65f8b4196f3` ("Pass the AG Grid width helpers a component target") reworked a helper its parent commit had just added, so it is folded into that commit.

### Findings

#### 1. High, not done: `useAgGrid` keeps an argument for one caller

Before the flex design every grid needed a fit when it was ready, so `useAgGrid` owned it. Now four of five callers pass nothing, `onGridReady` only stores the API for them, and `resizeOnNextTick` does nothing unless the argument was given. The composable carries the rule builder's sizing policy.

The clean shape: `useAgGrid()` takes nothing, and `RuleGrid.vue` calls its own `resize` when the grid is ready and when its headers change. `RuleGrid.vue` line 91 (`useAgGrid(resize)`) and line 93 (the watch) sit directly above the `refreshHighlight` block `dev` adds, and `dev` also wraps `onGridReady` there. Any edit to those lines conflicts.

#### 2. Medium, fixed: the width helper returned `tuple[float, float, int]`

`ag_grid_columns_and_viewport_width` returned three positional numbers. One caller unpacked `_, width, _`. `test_collection_builders.py` had `_builder_columns_and_grid_width`, a wrapper that only dropped the third. It also had `_assert_builder_column_width_kept`, which repeated the "wait for the grid to be wider" step that `assert_ag_grid_columns_fill_width(wider_than=...)` already has.

Now `ag_grid_widths(grid)` returns `AgGridWidths(columns, viewport, column_count)`, and the fields carry the notes the docstring had. The dragged-width test waits with `assert_ag_grid_columns_fill_width(grid, wider_than=...)` and then compares the column's width once. The dragged column's width is constant while the panel closes, which is what the test claims, so one read is enough.

#### 3. Low, fixed: Discard and Status repeated four settings

`editable`, `width`, `minWidth` and `flex: 0` were written out in both column definitions around a width constant. `ICON_COLUMN` is one `ColDef` both spread.

#### 4. Medium, fixed: the moved identifier builders kept four copies of one expression

The first review moved `flatListIdentifiers` and `pairedListIdentifiers` out of the component unchanged. The new module still built `{ name, id, src }` four times with a cast on each field, built the `new_collection` wrapper twice, and picked the inner collection type per row from two expressions that always agree. For a list of pairs there is one element type per list.

`datasetElement` and `newCollection` build those once, and the type is worked out once. Type narrowing on `"forward" in datasets` replaces the `as GenericPair` cast. Behavior is unchanged, including the order of the inner lists of a `list:list`, which still follows an object's key order. `pairedOrUnpairedRows.test.ts` pins the output for `list:list`, `list:paired` and `list:paired_or_unpaired` and was committed against the moved code first. The file went from 116 to 76 lines.

Unchanged and odd: a `list:list:paired` gets `paired_or_unpaired` elements with no outer list. The old code did the same. I did not pin it in a test.

#### 5. Low, not done: unused export of `READABLE_COLUMN_MIN_WIDTH`

See above.

#### 6. Low, not done: spread order in `FetchGrid.vue`

See above.

#### 7. Low, not done: repeated three-line pattern in the width tests

See above.

#### 8. Low, not done: `as object` cast

See above.

### Reviewed and found sound

- `FLEXED_COLUMN_DEFAULTS` as a spread constant. Each grid keeps its own `editable`, `sortable` and `filter`, so a shared `defaultColDef` would not fit, and a wrapper component around `AgGridVue` would be a layer for two properties.
- `PAIRED_DATASET_CELL_MIN_WIDTH` exported from the cell component: the cell knows what its content needs.
- The AG Grid helpers in `navigates_galaxy.py`. The file is 4,100 lines and was long before this branch; the grid cell helpers they sit beside are there too, and four test files use them. `dev` moves the upload helpers into `lib/galaxy/selenium`, so a mixin in `lib/galaxy_test` would go the wrong way.
- Reading the widths in one script call, so the two numbers come from one moment while a panel animates.
- `close_toolbox` requires an open panel where `open_toolbox` only ensures one. Its three callers all know the panel is open.
- The forward and reverse template lines and `unpairedTitle` (first review, findings 6 and 7): same reasons as before.
- No file crosses 1,000 lines. The creator is 907.

### Verification

On the final tree (`f8cc6419c18`; the history was reordered after the runs and the tree is byte-identical).

| Check | Result |
| --- | --- |
| vitest: `Collections`, `Landing`, `RuleBuilder`, `Form` | 548 passed |
| `vue-tsc --noEmit` | clean |
| eslint, prettier on changed client files | no errors; two existing event-hyphenation warnings in the creator |
| black, ruff on changed Python files | clean |
| mypy on changed Python files | 1,023 errors, 1,024 before; none new |
| Playwright: `test_collection_builders.py`, `test_collection_sheet.py`, `test_data_landing.py` | 21 passed |
| Playwright: `test_workflow_run.py -k sample_sheet` | 3 passed, 1 skipped |
| Selenium: the same three files | 21 passed |
| Selenium: `test_workflow_run.py -k sample_sheet` | 3 passed, 1 skipped |
| `git merge-tree` against `origin/dev` and `origin/release_26.2` | no conflicts |
