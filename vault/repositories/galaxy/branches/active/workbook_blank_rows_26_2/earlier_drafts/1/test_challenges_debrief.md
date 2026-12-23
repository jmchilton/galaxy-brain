Run via claude-fable-5-2 at low effort.

# Test challenges debrief

Challenged the tests on `workbook_blank_rows_26_2` at `a0b57e9ed27`. The changes are uncommitted in the worktree, in the two test files only. No `lib` change.

## Changes made

- **Dropped the `monkeypatch` of `BLANK_ROW_ALLOWANCE`.** `test_parse_reads_past_blank_rows_no_more_numerous_than_the_data` now parses a text workbook of 1200 data rows, each followed by an empty line. That is more blank rows than the allowance, so the test fails if the cutoff counts blank rows alone.
- **Renamed `test_parse_stops_reading_long_after_the_data` to `test_parse_does_not_read_rows_far_below_the_data`** and replaced `workbook_util.BLANK_ROW_ALLOWANCE * 100` with the literal row `100_000`. The test no longer needs the constant, so it runs against the base `lib`. The `workbook_util` module import is gone from `test_fetch_workbooks.py`.
- **Added two tests for the collection path**, which had none: `test_parse_for_collection_skips_blank_rows` and `test_parse_for_collection_rejects_row_with_values_but_no_element_identifier`. `parse_workbook_for_collection` is the second caller of the sample sheet `_load_row_data`, and its required column is "Element Identifier", not "URI". Both sit inside `TestWorkbookParsing` just before `class TestListToSampleSheetCollectionType`, with a `_parse_for_collection_payload` helper beside `_parse_payload`.

## Three tests belong in the baseline commit

These pass against the base `lib`, so by the process rule they are baseline tests. They currently sit in the third commit. Fold them into "Baseline tests ...":

- `test_fetch_workbooks.py::test_parse_generated_workbook_with_added_columns_over_instructions`
- `test_sample_sheet_workbook.py::TestWorkbookParsing::test_parse_generated_workbook_with_added_columns_over_instructions`
- `test_fetch_workbooks.py::test_parse_does_not_read_rows_far_below_the_data` (after the rename and literal above)

None of the three uses anything missing from the base. The existing baseline tests are unchanged.

## Challenged and kept

- **Unit layer.** Every test goes through the public `parse`, `parse_workbook` or `parse_workbook_for_collection` with a real xlsx or text workbook. None calls `read_data_rows` or `_is_empty_cell` directly, and none uses a mock.
- **No API test added.** The API parse tests already cover the route and the payload. The new behaviour is row handling inside a pure function, and the error is an existing exception type that the API already maps to a 400.
- **No E2E test.** The branch has no client change.
- **`test_parse_skips_empty_lines_in_text_workbook` next to `test_parse_skips_blank_rows[tsv]`.** They differ: the first has a truly empty line (a zero-length row, the old `IndexError` path), the second a line of empty cells.
- **`assert workbook.active.cell(row=4, column=...).value == "> 1."`** in the added-columns tests. It checks the fixture really has instruction text under the added column; without it the tests could pass for the wrong reason if the generated layout moves.
- **`test_parse_reports_every_row_with_values_but_no_uri`** pins the full message, including the cap at ten rows. The message is what the user sees, so the exact text is the behaviour.
- **Duplicated `_xlsx_base64`** in the two test files. Two lines, in different test trees; not worth a shared module.

## Not covered

- A note typed in the URI column below the data becoming a row (a decision in the initial debrief) has no test of its own.
- A row holding only added metadata and no identifying value being skipped silently is covered only through the instructions case.

## Validation

- Head `lib`: the two files plus `test/unit/data/dataset_collections/` pass, 155 tests.
- Base `lib` (`fe84c387a65`): 48 pass, 13 fail. The 48 include all six existing baseline tests and the three proposed above. The 13 are every other branch test, each failing at its own assertion or `pytest.raises`, except the sample sheet `test_parse_tsv_skips_blank_rows`, which hits the base's `IndexError` on an empty line. That error is the bug the test is for.
- Mutation check on a copy of the head `lib`: making the cutoff ignore the rows read fails only `test_parse_reads_past_blank_rows_no_more_numerous_than_the_data`; removing the cutoff fails only `test_parse_does_not_read_rows_far_below_the_data`.
- `ruff`, `black`, `isort` clean on both files.

## Sibling branch

Nothing was added at the end of either file, `test_workbook_util.py` is untouched, and no test asserts how numbers, dates or booleans are converted. The new collection tests assert only identifier and text columns.
