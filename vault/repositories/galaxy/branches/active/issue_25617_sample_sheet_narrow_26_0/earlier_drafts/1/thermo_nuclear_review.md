Run via Opus 5.6 (`claude-opus-5-6`) at high effort.

The fix works and the consolidation commit is right, but the column floor is in the wrong place. AG Grid already has a per-column `minWidth`. Declaring it in the four grids deletes the `columnApi` lookup and gives the same widths. I'd change that before this ships; the rest is smaller.

<details><summary>Review</summary>

Reviewed the committed state at d67136f2a5a against `origin/release_26.0`. The Galaxy tests were not run.

## High: declare the floor as `minWidth` instead of computing it in the fit

`client/src/composables/useAgGrid.ts:19-26`

`fitColumns` asks the grid for its columns, reads each definition, and turns `width` into a `minWidth` limit.

- **It changes what `width` means.** In AG Grid `width` is a starting width. Here it silently becomes a floor, so a column declared `width: 300` would never shrink below 300 px. The comment only describes narrow icon columns. No column does this today; the only two with a `width` are Discard and Status.
- **The rule is far from the columns it exists for.** Someone reading `width: 65` in the paired list builder can't tell that it also sets a minimum.
- **It adds a use of `columnApi`,** which `dev` has removed.
- **`dev` already declares it.** `FetchGrid.vue` there sets `minWidth: 100` in `defaultColDef`, for the same reason. After the merge there would be two mechanisms, with the fit's 125 px overriding the declared 100.

Change:

1. `useAgGrid.ts`: keep the version from 35b0da82572, `forceGridSize ?? (() => gridApi.value?.sizeColumnsToFit())`, which is `dev`'s. Replace `MIN_FITTED_COLUMN_WIDTH` with an exported `READABLE_COLUMN_MIN_WIDTH = 125`.
2. Add `minWidth: READABLE_COLUMN_MIN_WIDTH` to `defaultColDef` in `SampleSheetGrid.vue:315`, `DisplayCollectionAsSheet.vue`, `FetchGrid.vue:135` and `PairedOrUnpairedListCollectionCreator.vue:102`.
3. Add `minWidth: 65` next to `width: 65` on Discard and Status (`PairedOrUnpairedListCollectionCreator.vue:175,182`).

I compared both versions on a standalone page with AG Grid 30.2.1 and 31.3.4 (`dev`'s version), at grid widths of 231, 300, 430, 690, 1000 and 1400 px. Every column width matched, for a four column sheet and for the paired list builder's columns (125, 125, 65, 65 at 300 px; 136, 162, 65, 65 at 430 px).

What it costs:

- The floor also limits manual resizing. `dev`'s `FetchGrid` already accepts that.
- A new grid has to ask for the floor, as it does for its other column defaults.

What it gains when merging to `dev`: `useAgGrid.ts` only needs the constant, and `FetchGrid` swaps 100 for it.

If the floor stays in the fit, at least use `Math.min(width, MIN_FITTED_COLUMN_WIDTH)`, so a declared width can only lower it.

## Medium: `test_workflow_run.py` passes 1,000 lines

`lib/galaxy_test/selenium/test_workflow_run.py:324-383` takes the file from 938 to 1,017 lines. It is 1,416 on `dev`. The two tests and four helpers are about the wizard's layout and never run a workflow.

Change: move them and `WORKFLOW_SAMPLE_SHEET_INPUT` to a new `test_sample_sheet_wizard.py`. They need `_create_and_run_workflow_with_unique_name` and `_create_workflow_with_unique_name`; move those two to `RunsWorkflows` in `framework.py`. The new file can't conflict on `dev`; moving the two helpers still might.

## Low: the test chooses a browser backend to resize the window

`test_workflow_run.py:335-338` branches on `backend_type` and calls each driver directly. The driver protocol exists to hide this, and it has no resize method.

Change: add `set_window_size(width, height)` to `has_driver_protocol.py`, `has_driver.py`, `has_playwright_driver.py` and `has_driver_proxy.py`, with a case in `test/unit/selenium/test_has_driver.py`. The next narrow window test will need it too. If that is too much for a release branch, do it on `dev`.

## Low: leftover flex rule in `PasteData`

`client/src/components/Collections/wizard/PasteData.vue:55-58`. `display: flex; flex-flow: row wrap` came with the negative margins and minimum width this branch removes. The dropzone is already full width.

Change: delete the `.paste-data` rule. The jagged data warning would then probably fill the width instead of fitting its text; check that in a browser.

## Rejected alternatives

- **`suppressSizeToFit` on Discard and Status: the rejection holds.** Those columns grow on wide grids today (84 px in a 690 px grid, 122 px in a 1,000 px grid), and suppressing the fit would change that.
- **100 px instead of 125: the rejection holds.** A sample name was measured at 108 px.
- **Declaring `minWidth` on the columns isn't recorded as considered.** The normal review suggests dropping `dev`'s `minWidth: 100` when merging; I'd keep that approach and drop the one in the fit.

## Checked, no change needed

- **`w-100` on the two wrappers.** `.step-body` centres its children, so each full width step has to opt in, as `fill-grid` and `rule-builder` do. Changing `GenericWizard` would affect seven wizards. Dropping the wrapper doesn't work on `dev`, where it also holds the header help.
- **The consolidation commit, 35b0da82572.** It removes four copies and matches `dev`'s default.
- **`RuleGrid`.** It passes its own sizing function and has its own `defaultColDef`, so neither version affects it.

</details>
