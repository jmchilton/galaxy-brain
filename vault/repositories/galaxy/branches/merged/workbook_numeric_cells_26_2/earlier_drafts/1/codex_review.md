Run via gpt-6.3-astra at none effort.

# Codex review

Codex reported three findings. I fixed one in `1a26534b837`: a CSV or TSV uploaded against an existing collection now gets typed `int`, `float` and `boolean` values, as `parse_workbook` already gave. The other two I left: one belongs to the sibling branch and one is a test helper duplicated on purpose.

Codex could not read the repository. Its read-only sandbox fails to start on this host (`bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`). I kept the sandbox and put the diff and the full text of the three changed source files in the prompt, so it reviewed those and ran nothing. It did not see imported models, unchanged test code or callers.

Not acted on:

- **Identifier 0 ends the sheet.** Confirmed: `_load_row_data` stops at the first falsy first cell, so an Excel identifier of 0 or `FALSE` returns no rows. That check is in the sibling's loop. `workbook_blank_rows_26_2` treats 0 and `False` as values, and its session reported identifier 0 parsing as `'0'` on the merge of the two branches.
- **Duplicated `_typed_cells_workbook_base64`.** Confirmed. The sibling branch adds its own xlsx helper to the same two test files, so sharing one now would create a merge conflict. Worth doing after both land.

## Details

### P1: An Excel identifier of zero silently truncates an existing collection's sample sheet

`lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py:308`. The conversion runs after `_load_row_data`, which stops at the first falsy `row[0]`. For existing collections that cell is the element identifier, so numeric zero and boolean `False` end parsing before `cell_value_to_text` sees them. The same applies to `ParseWorkbook` with `prefix_columns_type="ModelObjects"`.

Scenario: identifiers `"0"` and `"1"`, XLSX rows `[0, "control"]` then `[1, "treated"]`. The parser returns no rows; the same TSV keeps both.

Triage: confirmed, owned by the sibling branch.

### P1: Existing-collection CSV and TSV imports leave typed columns as strings

`sample_sheet_workbook.py:308`. `parse_workbook` calls `_normalize_rows` for untyped workbooks and `parse_workbook_for_collection` does not. The new pass keeps existing numbers and booleans but does not turn strings into them.

Scenario: a TSV for an existing collection with `int`, `float` and `boolean` columns holding `3`, `2.5` and `TRUE` gives `"3"`, `"2.5"` and `"TRUE"`; the XLSX gives 3, 2.5 and true.

Triage: confirmed, predates the branch. Fixed: `parse_workbook_for_collection` now calls `_normalize_rows` for text workbooks, with a baseline test in the first commit.

### P3: The two test suites duplicate the same XLSX fixture builder

`test/unit/data/dataset_collections/test_sample_sheet_workbook.py:458` and `test/unit/app/tools/test_fetch_workbooks.py`. No runtime failure.

Triage: confirmed, left for after the sibling merges.

### Coverage

Reviewed: the three changed source files in full, and the diffs of the unit tests, the API test and the populator. Not seen: unchanged parts of the test and populator files, imported model definitions, other dependencies. No commands or tests were run.
