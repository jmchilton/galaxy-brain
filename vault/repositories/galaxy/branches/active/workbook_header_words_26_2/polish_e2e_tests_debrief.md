# Polish of the browser tests

Run via Claude Opus 5.6 at low effort.

Two browser tests of the newest commits are shorter, and one now takes a screenshot. All ten browser tests pass with Playwright and with Selenium after these changes.

## Changed

- **`test_second_workbook_replaces_mapping_of_first`** takes a screenshot at its end, with the alert and the disabled **Import** button. It was the only new test without one.
- **The expected columns of `workbook_example_5.tsv`** were listed in that test and in `test_unrelated_columns_of_workbook_are_ignored`. Both now use `_assert_example_5_mapping`, like the existing one for the first example.
- **`test_collection_input_sample_sheet_from_workbook_with_extra_columns`** has the ignored columns in a list of their own. The sheet and the check of the alert both use it.

What the tests check is the same as before.

## Checked, no change

- **Selectors:** all are in `navigation.yml`.
- **Waiting:** no sleeps. After the second upload, the test waits for the alert, which the first workbook doesn't have. So it can't read the old rule builder by mistake.
- **The disabled button** is checked without waiting. By then the test has opened and closed the source of the new rule builder, so the button is up to date.
- **The test in the workflow editor** was polished in the [first round](earlier_drafts/1/polish_e2e_tests_debrief.md) and hasn't changed.
