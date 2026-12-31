# Normal review of the re-scope

Review of the re-scoped branch (`563d2196add`) by a Fable 5.2 subagent, read-only, nothing run in a browser. No blocking defects. I acted on seven of its ten findings; the branch is now `0a20b6eb1c1`.

Acted on:

- **A dragged width was lost when a grid got new column definitions** (1). Checked in the AG Grid 31.3.4 source: `applyColumnState` applies `colDef.flex` again. `FLEXED_COLUMN_DEFAULTS` now uses `initialFlex`.
- **Discard and Status headers were clipped** (2). Confirmed in a screenshot ("D..", "S..."). They are 100 px now, and the headers read in full.
- **`resize` defaulting to a no-op** (3). `useAgGrid` no longer returns `resize`. `resizeOnNextTick` stays, documented as only for a grid that passes a sizing function, because changing `RuleGrid` conflicts with `dev`.
- **Fixed 2 px tolerance** (6) and **header selector** (8) in the shared E2E helper: tolerance follows the column count, and the selector skips floating filter cells.
- **The dragged-width test passed without the fix** (7). It now also asserts the columns fill the wider grid, which fails on the base.
- **Stale doc comment** (9), and **dataset column weight** (10): the pair column takes twice the spare width of an identifier column.

Not acted on:

- **`FetchGrid` minimum is 100 px after merging with `dev`, 125 px elsewhere** (4). It works; noted for the PR description so whoever merges forward can drop `dev`'s line.
- **125 px minimum on `FetchGrid` checkbox columns** (5). More sideways scrolling in a narrow data landing; accepted with the scope decision, and a choice for John.
- **`READABLE_COLUMN_MIN_WIDTH` has no importer here** (9). Kept exported: #25617's branch imports the same name.

## Details

1. **Medium/low: a dragged column snaps back to flexed width whenever `columnDefs` is re-set.** `useAgGrid.ts`. A drag nulls the column's flex (`Column.setActualWidth`), but on a new `columnDefs` array `applyColumnState` reads `colDef.flex` from the merged default and calls `setFlex(1)` again. Hits `DisplayCollectionAsSheet`, `SampleSheetGrid` and `FetchGrid`, whose column definitions are recomputed; the builder is mostly safe. Fix: `initialFlex: 1`; `flex: 0` on Discard/Status still wins.
2. **Low: Discard/Status headers likely clipped at every width.** 65 px less about 36 px of header padding. Before, `sizeColumnsToFit` grew them in a wide grid.
3. **Low: `resize` defaulting to a no-op is a trap.** Still returned to every caller, but only `RuleGrid` gets an effect. #25617's branch calls `resize()` in `DisplayCollectionAsSheet` and exposes `redraw: resize` in the builder; both become silent no-ops on merge.
4. **Low: semantic merge with `dev`'s `FetchGrid.vue`.** `dev` adds `minWidth: 100` at the end of the same `defaultColDef`; merged result is `{initialFlex: 1, minWidth: 100}`, and `dev`'s comment describes the removed fit.
5. **Low: 125 px minimum on `FetchGrid` boolean columns** (`deferred`, `to_posix_lines`, `space_to_tab`, `auto_decompress`). A landing with URL, name, type, genome and two or three booleans scrolls sideways under about 750 to 875 px, where it used to squeeze. No other column in the four grids needs to be narrower.
6. **Low: 2 px tolerance in `assert_ag_grid_columns_fill_width` doesn't scale.** Each flexed column is rounded, so the shortfall can reach about half a pixel per column.
7. **Low: `test_build_paired_list_keeps_dragged_column_width` passes on the base**, where the grid never refits. The other three new tests fail on the base.
8. **Nit: `.ag-header-cell` also matches floating filter cells.** Column virtualisation is not a problem for current uses; the docstring should say the sum is only reliable near the viewport width.
9. **Nit: `READABLE_COLUMN_MIN_WIDTH` has no importer on this branch**, and its comment said "fitted".
10. **Nit: Dataset(s) and the identifier share width equally** though the pair cell has about 200 px of fixed chrome.

Checked and found sound: flex with `minWidth` (all columns drop to minimum and the grid scrolls); `flex: 0` on Discard/Status; a drag removes flex from that column only, and a click on the handle changes nothing; a grid first drawn hidden or zero-width reflexes when it gets a width (`v-show` tab, wizard steps, modals, `autoHeight`); columns arriving after grid ready are flexed without `sizeColumnsToFit`; no column definition sets `width`, `maxWidth`, `suppressSizeToFit` or `pinned` other than Discard/Status; five `useAgGrid` callers, same as `dev`; no remaining reference to the removed redraw chain; the rows module move preserves behavior; E2E helpers work on both backends. Merging with `issue_25617_sample_sheet_narrow_26_0` conflicts textually in eight files, as expected between 26.0 and 26.2.
