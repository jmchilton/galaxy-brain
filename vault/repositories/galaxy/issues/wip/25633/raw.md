Found while fixing `TestCollectionBuilders::test_build_paired_list_swapped` under Selenium (branch `selenium_paired_list_swapped_26_2`, record `vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/`). Present on `release_26.2` at `445a341bf1d` and on `dev`; not checked on older releases, but the cell layout predates #25552.

## What happens

Build a list of pairs from two datasets in the history panel ("Advanced Build List" > list:paired), with a side panel (Tools, Upload) open in a 1280 px wide window. Pair two rows by hand. The paired row shows the swap and unpair buttons and then only "FC" / "RE": the starts of "FORWARD" and "REVERSE". Neither dataset name is visible, so the user cannot tell which datasets were paired or which one is forward. There is no tooltip. An unpaired row has one icon and its name is partly visible.

Screenshot from CI: artifact "Selenium debug info (3.11, 0)" of https://github.com/jmchilton/galaxy/actions/runs/52727231952, `test_build_paired_list_swapped*/last.png`.

## Measurements (Chrome 159, 1280x800 viewport, release_26.2)

- Upload panel open: center panel 576 px, grid 399 px. Columns after `sizeColumnsToFit`: Dataset(s) 149, List Identifier 150, Discard 49, Status 49 (headers of the last two read "D" and "S").
- In the pair cell: drag handle at 18 px, buttons from 51 px, `.text-container` starts at 119 px and is 7 px wide. The forward name starts 197 px into the cell: 48 px past the cell's right edge.
- Column defaults are 200 + 200 + 65 + 65 = 530, scaled to the grid's width. The name starts to show only when the Dataset(s) column is wider than about 220 px, so the grid has to be wider than about 580 px.
- Closing the side panel afterwards widens the grid to 699 px but the columns stay at 149/150/49/49: the grid fits its columns once, in `onGridReady`, and never again on resize. 300 px of the grid stays empty.

## Code

- `client/src/components/Collections/common/PairedDatasetCellComponent.vue`: `.paired-datasets-cell` is a flex row of two `GButton`s (2x icons) and `.text-container` (`overflow: hidden; white-space: nowrap; text-overflow: ellipsis`). The ellipsis never applies because the text sits in child spans of a column flex container.
- `client/src/components/Collections/PairedOrUnpairedListCollectionCreator.vue`: `columnDefs` gives the datasets and identifier columns no width; discard and status get `width: 65`. `useAgGrid()` calls `sizeColumnsToFit()` on grid ready only.

## Options, none done

- Column minimum widths so the grid scrolls sideways instead of clipping. The unmerged `issue_25617_sample_sheet_narrow_26_0` branch already gives these columns `minWidth: 125` (65 for discard/status) on `release_26.0`; the pair column would need about 330 px on top of that. This is the smallest change, but at 399 px the identifier column is then off screen.
- Rework the pair cell for narrow widths: smaller or stacked buttons, names before or without the FORWARD/REVERSE labels, per-line ellipsis and a `title` with the full name.
- Re-fit the columns when the grid's width changes (separate, small).

## Tests

The Selenium backend already detects this: `wait_for_visible` on `[data-description="forward dataset name"]` times out because Selenium counts an element clipped by `overflow: hidden` as not displayed. Playwright's visibility check ignores clipping, so the Playwright CI job passed. `test_build_paired_list_swapped` now closes the Upload panel before opening the builder (`upload_activity_close`) so the names have room; once the cell is fixed that call can be dropped, and the test then covers the narrow layout under Selenium.
