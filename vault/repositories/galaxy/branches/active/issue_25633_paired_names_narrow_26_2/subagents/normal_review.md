# Normal review

Review of the initial implementation (`e513c8f00a1`, `f79cfcc0bfb`) by a Fable 5.2 subagent, read-only. It found one real behavior problem and I fixed it: the refit on a width change threw away widths the user had dragged, and the comment claimed the opposite. Refitting is now an option of `useAgGrid` that stops once the user sizes a column. I also made the E2E test assert the property itself (columns fill the grid) rather than a 19 px growth, and added the extension to the unpaired tooltip.

Not acted on:

- **Discard and Status are out of view in a 400 px grid** (finding 2). Accepted, as the issue proposed: pinning them would leave less room than the pair cell needs. It is the choice to look at in the debrief.
- **Other grids still fit once** (finding 4). Refit stays opt-in for this builder. `FetchGrid`, `SampleSheetGrid`, `DisplayCollectionAsSheet` and `RuleGrid` can take the option later; left for the scope evaluation.
- **`title` on the line, not the name span** (finding 6). The line is the larger hover target.
- **`importOriginal<typeof import(...)>`** (finding 6). ESLint forbids `import()` types here (`consistent-type-imports`).

## Details

### 1. Medium: refit throws away widths the user dragged, and the comment says the opposite

`client/src/composables/useAgGrid.ts`. In AG Grid 31.3.4 `sizeColumnsToFit` calls `resetActualWidth` on every column before scaling, which sets it back to the column definition's `width`, or 200, clamped to `minWidth`. Before this branch the fit ran once, so a dragged width lasted for the life of the grid. With the refit, any change in the grid's width reset all columns: a side panel toggle, a window resize, a history panel drag.

Suggested: correct the comment at least; better, stop refitting once the user has sized a column (`columnResized` with source `uiColumnResized`); or scale the widths in the composable.

**Done:** the second. `useAgGrid(forceGridSize, { refitOnWidthChange })` registers both listeners when the grid is ready, and a user-sized column ends the refitting. Unit tests cover the flag and that the grid's own fit doesn't set it.

### 2. Low/Medium: at 399 px, Discard and Status are out of view and not in the DOM

The minimums sum to 330 + 125 + 65 + 65 = 585 px for `list:paired`, and 710 px for nested paired lists. In a 399 px grid, List Identifier shows about 69 px and Discard and Status are off screen; AG Grid doesn't render off-screen columns, so a future E2E test that touches those cells with a panel open would not find them. The flat variants fit (380 px). `list:list` is 505 px, with both identifier columns in view.

### 3. Low: the E2E test proved the refit with a thin margin

`test_build_paired_list_columns_fit_grid_width` compared the Dataset(s) header's width before and after closing the Upload panel. The margin was about 19 px (330 to about 349), and the test would fail with an unhelpful message if the center panel were narrower.

**Done:** the test now asserts that the columns are wider than the grid beside the Upload panel, and that after closing it the grid is wider and the columns' summed width matches the grid's within 2 px.

### 4. Low: other `useAgGrid` callers still fit once

Opt-in, and only the paired builder opts in.

### 5. Low: unpaired tooltip omits the extension

The unpaired line can cut off the trailing `(ext)`, and `title` was the name alone. **Done:** the tooltip includes the extension when the cell shows it.

### 6. Nits

- `title` sits on the whole line but carries only the name. A native `title` isn't reachable by keyboard, but the full text stays in the DOM, so nothing is lost for screen readers.
- `(await importOriginal()) as object` works; the typed form is more idiomatic.
- The mocked `useAgGrid` returned no `onGridSizeChanged`. Moot now: the builder no longer binds it.

### 7. Nit: unit test value

The composable tests pin the guard logic against a mocked API and can't catch finding 1. **Done:** tests for the user-sized flag added with the fix.

### Checked and found sound

- No resize loop: `gridSizeChanged` comes from a ResizeObserver on the grid's host element, whose size the columns don't change.
- A second fit right after `gridReady` is harmless.
- A hidden grid reports width 0 and is skipped; Back and Next rebuild the grid anyway.
- `sizeColumnsToFit` pins columns at their `minWidth` and the grid scrolls when the minimums exceed it. `minWidth: 65` on Discard and Status overrides the 125 default.
- The constant, its comment and the three `minWidth` lines match `issue_25617_sample_sheet_narrow_26_0` exactly.
- CSS: `min-width: 0` lets the text shrink, the ellipsis applies on each line, `flex-shrink: 0` keeps the controls whole, and AG Grid's cell still clips overflow. No row height change.
- A named export from a non-setup SFC script has precedent (`RuleCollectionBuilder.vue`, `ResolutionIndex.vue`).
- The cell is used by this builder only (`ListWizard.vue`, `CollectionCreatorIndex.vue`).
- The baseline commit touches only the cell's test and doesn't depend on the new class.
