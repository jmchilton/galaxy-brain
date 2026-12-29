Run via gpt-6.3-astra at none effort.

# Codex review

Codex reported eight findings on the re-scoped branch. I fixed two: a whole number that Excel stored as a float is now an integer in an `int` column, and prefilled template cells in number and boolean columns keep the General format. Two belong to the sibling branch, two need a decision from John, and two I left as they are.

Codex could not read the repository: its read-only sandbox fails to start on this host (`bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`). I kept the sandbox and put the diff, the four relevant source files, the base version of the replaced code and the two boolean helpers in the prompt. It ran nothing.

Not acted on:

- **A 0 or `FALSE` identifier or URI ends the sheet** (two findings). Confirmed, in the row loops the sibling branch owns. `workbook_blank_rows_26_2` treats 0 and `False` as values, and its session checked identifier 0 on the merge of the two branches.
- **Excel boolean text is read more strictly than text files.** Confirmed and deliberate: `badbool` in an Excel boolean column failed validation before this branch and still does, while a text file reads it as false. Making Excel lenient would turn errors into silent false values; making text files strict breaks sheets that load today. Needs John's decision. One difference is new: `1` in an optional boolean column is true from Excel and false from a text file.
- **The URI validation in sample sheet templates references `E2` for every prefix column.** Confirmed in the code and older than the branch. What Excel does with it is not checked here, and no spreadsheet program is on this host. Needs a decision on whether to fix it with this branch.
- **Two column definitions with the same name.** Refuted as a regression that matters: both definitions write to one row key, so such a sheet was already ambiguous. The old code converted a cell twice; the new code uses the last definition.
- **Duplicated `_typed_cells_workbook_base64`.** Confirmed. Sharing it now would conflict with the sibling's helpers in the same files.

## Details

### P1: A zero or false existing-collection identifier silently truncates the import

`sample_sheet_workbook.py:340`. Conversion runs after `_load_row_data`, which stops at any falsy first cell. XLSX identifiers 0, 1, 2 return no rows; the TSV returns all three. Triage: confirmed, sibling's loop.

### P1: Excel boolean conversion disagrees with the existing text-file conversion

`sample_sheet_workbook.py:238`. The Excel reader accepts optional `1` as true, strips whitespace and keeps unrecognized text; the text helpers return false for those. Triage: needs decision.

### P1: The numeric fast path accepts floats unchanged in integer columns

`sample_sheet_workbook.py:262`. A cell stored as `3.0` or `3E+0` in an `int` column was read as float 3.0 and rejected by validation; the TSV cell `3` passes. Triage: confirmed and fixed for whole floats. A fractional 1.5 stays a float and fails validation, as it did on the base; an integer in a `float` column stays an integer, which validation accepts and existing sheets already store.

### P2: Falsy typed URI cells terminate fetch parsing before text conversion

`fetch/workbooks.py:223`. A numeric 0 in the first URI cell ends the sheet. Triage: confirmed, sibling's loop.

### P2: Prefilled numeric and boolean columns are incorrectly formatted as Text

`sample_sheet_workbook.py:475`. `prefix_values` rows can be longer than the prefix columns, and every supplied cell got the Text format. Triage: confirmed and fixed; only cells in text columns are formatted.

### P2: Duplicated URI validation prevents entry of valid text identifiers in generated templates

`sample_sheet_workbook.py:596`. `_add_prefix_column_validations` hardcodes `E2` and applies URI validation to every prefix column, including the element identifier. Triage: the code is as described and predates the branch; needs decision.

### P2: Collapsing duplicate column definitions changes existing CSV and TSV results

`sample_sheet_workbook.py:239`. Triage: refuted as above.

### P3: The two test suites duplicate the typed-workbook fixture builder

Triage: confirmed, left for after both branches land.

### Coverage

Reviewed: four full modules, the base implementation of the replaced code, the boolean helpers, and the diffs of the test files. Not seen: the rest of the test files, imported models, header inference and other repository files. No commands or tests were run.
