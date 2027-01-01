Run via opus at high effort.

# E2E test polish debrief, second round

The workbook test needed no changes, and it passes with Selenium on the final head `716121ca84c`, with the server code of the expanded branch.

## Reviewed

- **Selectors:** all in `navigation.yml`. The hidden file input has a `data-description`, as on 26.2 and `dev`.
- **Waits:** no sleeps.
- **Shared helpers:** the upload happens once, so it has none. 26.2 and `dev` have their own.
- **Result:** the same file is listed twice, and only the wrong checksum turns red.

## Tried and taken back

The checksum cells are out of view in the first screenshot. I tried to scroll to them with the existing `_scroll_to_end_of_table`, and the test failed. The helper clicks the middle of the first cell. Here the cell is 258 pixels wide and about half of it is visible, so the click most likely misses the table. The screenshot still shows the rule "Set column C as Hash (SHA256)".

## Screenshots

`rules_workbook_sha256_column` and `rules_workbook_sha256_column_imported`. The second shows "right checksum" in green and "wrong checksum" in red.

## Checks

Run twice: 1 failed with the scrolling, then 1 passed on the final head. The client wasn't rebuilt, because it didn't change. Playwright wasn't run: `release_25.1` has no Playwright backend.

For merging forward, see the [first round's debriefs](../1/test_challenges_debrief.md): the line that uploads the file has to change from 26.0 on.
