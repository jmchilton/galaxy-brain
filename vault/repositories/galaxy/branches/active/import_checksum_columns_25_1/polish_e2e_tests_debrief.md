Run via opus at high effort.

# E2E test polish debrief, third round

The workbook test now has its checksum column first, so its screenshot shows the checksums, and it passes with Selenium. Commit `928f34745fe`.

## Change

`test_rules_workbook_with_sha256_column` writes the columns as `SHA256,URI,Name` instead of `URI,Name,SHA256`. The table in the wizard has room for about half a column, and the checksums were out of view. Scrolling to them failed in the [second round](earlier_drafts/2/polish_e2e_tests_debrief.md); this needs no scrolling.

## Reviewed, no change needed

- **Selectors:** all in `navigation.yml`. The hidden file input has a `data-description`.
- **Waits:** no sleeps.
- **Shared helpers:** the upload happens once, so it has none. 26.2 has its own.
- **Result:** the same file is listed twice, and only the wrong checksum turns red.

## Screenshots

- `rules_workbook_sha256_column`: the rule "Set column A as Hash (SHA256)" and the start of both checksums.
- `rules_workbook_sha256_column_imported`: "right checksum" in green and "wrong checksum" in red.

## Checks

1 passed in 59 seconds, with CI's strict check for datasets without a history. The client was built at `8aa31ac96fb`. The client changes since then are only in the sample sheet grid, which this test doesn't open. Playwright wasn't run: `release_25.1` has no Playwright backend.

When merging forward, the line that uploads the file has to change from 26.0 on, see the [first round](earlier_drafts/1/test_challenges_debrief.md).
