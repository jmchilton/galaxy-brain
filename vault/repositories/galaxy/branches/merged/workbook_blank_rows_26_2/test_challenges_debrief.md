Run via claude-fable-5-2 at low effort.

# Test challenges debrief

Second round, after the re-scope. Challenged the tests on `workbook_blank_rows_26_2` at `c75196349c5` afresh. The changes are uncommitted in the worktree, in the two test files only. No `lib` change, no import change.

## Changes made

Both belong in the fix commit: they fail against the base `lib`.

- **`test_fetch_workbooks.py::test_parse_reports_every_row_with_values_but_no_uri` now runs for `xlsx` and `tsv`.** It was xlsx only. The Excel reader leaves blank rows out and reports each row's own number; the text reader counts every line. Nothing checked that the two agree on the row number shown to the user once a blank row comes first. The tsv case is the only test that fails if the default `iter_numbered_rows` stops counting blank rows.
- **Added `test_sample_sheet_workbook.py::TestWorkbookParsing::test_parse_rejects_row_holding_only_zero_and_false`**, after `test_parse_rejects_row_with_values_but_no_uri`. A row holding only `0` and `FALSE` is rejected, not skipped as blank. `_is_empty_cell` documents this and no test covered it: the existing rejection tests all carry a text identifier too. It asserts only the rejection message, nothing about how the values are converted.

## Challenged and kept

- **Unit layer.** Every test goes through the public `parse`, `parse_workbook` or `parse_workbook_for_collection` with a real xlsx or text workbook. None uses a mock, and none calls `read_data_rows`, `_is_empty_cell` or `_is_blank_row`.
- **The direct `iter_numbered_rows` assertion in `test_parse_reads_xlsx_row_far_below_the_data`.** It is the one place a test reaches below `parse`. Kept, because that rows between are not visited is the point of the re-scope and `parse` returns the same rows either way. It stays in the same test as the `parse` assertion on purpose: on the base that assertion fails first, so the test fails at its own assertion and not because the method is missing.
- **`test_parse_reads_text_row_after_many_empty_lines`.** It looked like a leftover of the dropped cutoff. Kept: it is the only test that fails if a blank-row cutoff returns to `read_data_rows`, because the Excel reader never hands that function a blank row.
- **`test_parse_skips_empty_lines_in_text_workbook` beside `test_parse_skips_blank_rows[tsv]`.** The first has a zero-length row, the second rows of empty cells.
- **`assert workbook.active.cell(row=4, column=...).value == "> 1."`** in the added-columns tests. It proves the fixture has instruction text under the added column.
- **Duplicated `_xlsx_base64` and `_write_rows`** in the two test files. A few lines each, in different test trees.
- **No API test.** The existing API parse tests cover the routes and payloads. The change is row handling in pure functions, and the error is an exception type the API already maps to a 400.
- **No E2E test.** The branch has no client change.

## Baseline commit

Nothing moves. The nine tests in the "Baseline tests" commit pass against the base `lib` and are unchanged. Every other branch test fails against it, including the two changed here.

## Not covered

- `ExcelReadOnlyWorkbook.iter_numbered_rows` sorts the rows it yields. Removing the sort fails no test: openpyxl writes rows in order, so a test workbook with rows out of order needs hand-written XML.
- A required column that is not the first column of the sheet.

## Validation

- Head `lib`: the two files plus `test/unit/data/dataset_collections/` pass, 160 tests.
- Base `lib` (`fe84c387a65`), the two files: 48 pass, 18 fail. The 18 are every non-baseline branch test. Each fails at its own assertion or `pytest.raises`, except `test_parse_tsv_skips_blank_rows`, which hits the base's `IndexError` on an empty line. That error is the bug the test is for.
- Mutations on a copy of the head `lib`, each failing exactly one test:

| Mutation | Test that fails |
|---|---|
| Excel reader falls back to enumerating `iter_rows` | `test_parse_reads_xlsx_row_far_below_the_data` |
| `_is_empty_cell` treats any falsy value as empty | `test_parse_rejects_row_holding_only_zero_and_false` |
| Default `iter_numbered_rows` numbers only non-blank rows | `test_parse_reports_every_row_with_values_but_no_uri[tsv]` |
| `read_data_rows` stops after 1000 blank rows | `test_parse_reads_text_row_after_many_empty_lines` |
| Excel reader does not sort rows | none |

- `ruff`, `black`, `isort` clean on both files.

## Sibling branch

No import was added, removed or reordered. Nothing was added at the end of either file, and `test_workbook_util.py` is untouched. The edited test is mid-file before `test_parse_paired_list`; the new one is inside `TestWorkbookParsing` before `class TestListToSampleSheetCollectionType`.
