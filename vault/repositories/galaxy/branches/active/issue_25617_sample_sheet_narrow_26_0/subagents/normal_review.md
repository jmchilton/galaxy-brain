# Normal review

The reviewer found the client fix sound but both new tests broken on the Selenium backend that CI runs. I fixed the tests, changed how the column floor is applied, and split the `useAgGrid` consolidation into its own commit.

Acted on:

- Pasted rows are space separated: Selenium presses the Tab key for a tab.
- Dropped the header check. At 800 px the header is outside the visible part of the grid, which Selenium reports as not displayed, and whether "Condition" fits in 125 px depends on the system font.
- `defaultMinWidth` sets the floor, so columns that arrive during AG Grid's own retries get it too. Per-column limits now cover only columns that set a width.

Not acted on:

- **`suppressSizeToFit` on Discard and Status instead of column limits.** They would stay at 65 px on wide grids, where they grow today and their headers can be read.
- **`DisplayCollectionAsSheet` and `FetchGrid` don't refit when their columns change after the grid is ready.** Not caused by this branch; left for the scope evaluation.

## Merging forward to `dev`

A trial merge conflicts in `SampleSheetWizard.vue`, `DisplayCollectionAsSheet.vue`, `SampleSheetGrid.vue`, `FetchGrid.vue`, `useAgGrid.ts` and `test_workflow_run.py`.

- `SampleSheetWizard.vue`: add `w-100` to `dev`'s wrapper, which also holds `PasteSampleSheetHeaderHelp`. `PasteData.vue` merges cleanly and loses its `min-width`, so taking `dev`'s side unchanged would shrink the paste box.
- `useAgGrid.ts`: keep `dev`'s version and add the floor. There is no `columnApi` there; use `gridApi.value.getColumns()`.
- `FetchGrid.vue`: `dev` sets `minWidth: 100`, which the 125 px floor overrides when fitting. Drop it unless it's wanted as the limit for manual resizing.
- `DisplayCollectionAsSheet.vue`, `SampleSheetGrid.vue`: take `dev`'s side.

<details><summary>Review</summary>

Run via Opus at high effort, against 35b9d973c03 and 5c93e0476f5. Behavior was checked with standalone pages (AG Grid 30.2.1, Selenium's `isDisplayed`, chromedriver 159); Galaxy and the new tests were not run.

1. **High: tabs in the pasted rows.** Selenium's `send_keys` presses Tab for `\t` and leaves the textarea. Reproduced: `u1\tS1\nu2\tS2` left only `u1`. `rawToTable` splits on whitespace when there is no tab.
2. **High: "Condition" header not displayed for Selenium.** The grid is about 231 px wide and the header text starts about 269 px in. Reproduced on real AG Grid: not displayed from 200 to 260 px, displayed from 280 px.
3. **Medium: 125 px leaves about 2 px for "Condition".** With DejaVu Sans Bold it would need about 133 px (calculated, not measured). A sample name would need about 114 px.
4. **Medium: per-column limits are more complex than needed.** `dev` has no `columnApi`. Columns missing from `columnLimits` get no floor if they arrive while AG Grid retries a zero-width grid; no current screen triggers this.
5. **Medium: merge forward.** See above.
6. **Low, not from this branch: columns changed after the grid is ready aren't refitted.** `DisplayCollectionAsSheet`'s watcher calls `resize()` before Vue passes on the new `columnDefs`.

Found sound: how AG Grid applies the limits; that all four grids have their columns before `gridReady`; `RuleGrid`, which passes its own function; both places that render `PasteData`; element arguments to `execute_script` on both backends; setting the window size in a test.

</details>
