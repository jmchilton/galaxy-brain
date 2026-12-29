Run via Claude Fable 5.2.

**Recommendation: (b) expand the scope, modestly, with two additions.** First, make the `int`, `float` and `boolean` columns of an Excel sample sheet agree with the same sheet as CSV: a number or boolean stored as text (`"3"`, `"TRUE"`) is converted as `_normalize_rows` already does for text files, and a boolean in an `int` or `float` column is turned into text so validation rejects it. Second, have the generated templates (fetch and sample sheet) format their text columns as Text, so a name typed as `001` keeps its zeros and never reaches Galaxy as a number. Neither addition touches the row loops owned by `workbook_blank_rows_26_2`. Everything already on the branch stays, the target stays `release_26.2`, and the other items reviewers raised are follow-ups or belong to the sibling.

## Possible Decompositions

The branch is 106 added lines in three `lib` files and 221 lines of tests, in six commits. These are ways it could split; no split is recommended here.

**One PR.** The six commits as they are, baseline tests first.

**Baseline tests, then the fix.**

1. `fae9647b672` alone: tests that pin current behavior, no `lib` change.
2. The other five commits.

**By bug, three PRs.**

1. Existing-collection text workbooks get typed values (`parse_workbook_for_collection` calls `_normalize_rows`), with its baseline test. It predates the branch, needs none of the new code and could land first. Commit `ef5e3212105` folds this call into `_match_rows_to_column_types`, so that function would need to be split or this piece land first as a plain `if not workbook.typed` call.
2. Fetch workbooks: `cell_value_to_text` and `_duration_to_text` in `workbook_util.py`, the header cell change in `read_column_header_titles`, `_cells_to_text` in `fetch/workbooks.py`, the fetch unit tests, the API test and the `parse_fetch_workbook` populator. This is the bug the plan reports.
3. Sample sheets: `_text_columns_to_text` and `_match_rows_to_column_types`, with `TestTypedExcelCells`. Depends on 2 for `cell_value_to_text`, and on 1 for the shape of `_match_rows_to_column_types`.

**With the recommended additions.** The typed-column addition belongs with piece 3. The template formatting is generation code only and can be its own PR at any point in the order, including after everything else.

## Scopes considered

### 1. As implemented

Excel cells holding numbers, dates, booleans and durations are read as text in every text column of fetch workbooks and sample sheets, and in header cells. Text workbooks for an existing collection get typed `int`, `float` and `boolean` values. Covered by unit tests and one API test.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers the plan and its "check sample sheets" item</li><li>Already wider than the plan: header cells and the existing-collection CSV fix</li><li>Merges cleanly with the sibling, checked three times</li></ul> | <ul><li>Typed columns still differ between Excel and CSV, in the function the branch added to make them agree</li><li>Leading zeros are still lost, including from Galaxy's own template</li></ul> |

### 2. Typed sample sheet columns agree between Excel and CSV (recommended addition)

In an Excel sample sheet, text in an `int`, `float` or `boolean` column goes through the same conversion as a text file, and a boolean in an `int` or `float` column becomes `TRUE`/`FALSE` text so validation rejects it. Both changes sit in `_text_columns_to_text` / `_match_rows_to_column_types`, after the row loop.

| Pros | Cons |
| --- | --- |
| <ul><li>Numbers stored as text are common in Excel (pasted data, text-formatted cells); today the row fails with "3 was not an integer"</li><li>Finishes what `_match_rows_to_column_types` says it does: the same values from both kinds of workbook</li><li>Closes two of the three items the normal review left open</li><li>Small: reuse the per-type conversion in `_normalize_rows`</li></ul> | <ul><li>`_normalize_rows` needs its per-cell conversion pulled out so both paths share it; this branch owns that function</li><li>`"3.0"` in an `int` column still fails, as it does for CSV</li></ul> |

<details>

`_normalize_rows` says "this code does not apply to Excel" because openpyxl already gives typed values. That holds only when the cell is stored as a number. The branch has since made the Excel path a per-column pass, so the remaining difference is one branch: a `str` in a typed column.

`validate_column_value` in `sample_sheet_util.py` accepts `True` for `int` because `bool` is an `int`. Fixing it there changes validation for every API route and is listed separately as scope 6. Turning the boolean into text in the Excel pass gives the same result as the CSV route (`int("TRUE")` fails, the text stays, validation rejects it) without touching the shared validator.

</details>

### 3. Generated templates format text columns as Text (recommended addition)

`generate` in `fetch/workbooks.py` and `generate_workbook` in `sample_sheet_workbook.py` set the Text number format (`@`) on columns that hold text: URI, identifiers, name, genome, `string` and `element_identifier` columns. `int` and `float` columns keep their numeric format and validation.

| Pros | Cons |
| --- | --- |
| <ul><li>Prevents the one loss the plan calls unrecoverable: `001` typed into Galaxy's template stays `001`</li><li>Also stops Excel turning names like `1-2` or `MARCH1` into dates</li><li>The field guide starts from a downloaded template, so this is the path its readers take</li><li>Generation code only; no overlap with the sibling</li></ul> | <ul><li>Does nothing for sheets users build themselves; the parser conversion is still needed</li><li>Needs a look in Excel, LibreOffice and Google Sheets to confirm a column-level format is kept for cells typed later; I did not check this</li><li>Must be a column style, not per-cell styles, or the sheet gains a large used range, which the sibling's plan warns about</li><li>Changes generated files on a release branch, though only their formatting</li></ul> |

<details>

No generated workbook sets a number format today (`grep number_format` finds nothing in the three files). If the column-level format turns out not to hold in spreadsheet programs, drop this addition to a follow-up and keep the rest.

</details>

### 4. Convert each cell as it is read, inside the row loops

Move the conversion into both `_load_row_data` loops so they return what `ParsedRows` says and the two post-passes go away. The thermo-nuclear review called this the cleanest design.

| Pros | Cons |
| --- | --- |
| <ul><li>One pass, honest return types, no `Sequence[Mapping[str, Any]]`</li><li>Row numbers are at hand, so errors could name a cell</li></ul> | <ul><li>Not available to this branch: the loops belong to `workbook_blank_rows_26_2`</li><li>No behavior change for users</li></ul> |

Follow-up after both branches land.

### 5. Reject reserved sample sheet column names

A column definition named `dbkey`, `url` or `list_identifiers` shares its row key with the built-in column of that name, so one overwrites the other. Fix by rejecting those names in `SampleSheetColumnDefinitionModel`, or by keying rows differently in the loop.

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug, found by the review</li></ul> | <ul><li>Predates the branch and is not about cell types</li><li>Rejecting names is an API change that can break stored workflows with such a column; keying differently is in the sibling's loop</li><li>Needs a design decision on which fix</li></ul> |

Separate change; worth its own issue.

### 6. Reject booleans in `int` and `float` columns in the shared validator

Change `validate_column_value` in `sample_sheet_util.py` so `True` is not an integer.

| Pros | Cons |
| --- | --- |
| <ul><li>One line, fixes every route including direct API rows</li></ul> | <ul><li>File not otherwise touched; changes validation of API payloads on a release branch</li><li>Scope 2 already covers the workbook route</li></ul> |

Small separate PR.

### 7. Identifier `0` or `FALSE` ends the sheet

Codex found that `_load_row_data` stops at a falsy first cell, so an Excel identifier of 0 returns no rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Same user story as this branch: numeric sample names</li></ul> | <ul><li>The check is in the sibling's loop; the sibling already treats 0 and `False` as values and reported `'0'` on the merge of the two branches</li></ul> |

Belongs to the sibling. The numeric-name story is only complete with both branches merged, so the PR description should say so.

### 8. Error naming the cell for dates, durations and booleans

The plan allowed either converting these or rejecting them with a clear error. A date in an identifier column becomes ISO text, which may not be what the sheet shows (`1/15/2026`).

| Pros | Cons |
| --- | --- |
| <ul><li>No silent change of what the user typed</li></ul> | <ul><li>Excel and text files would give different results for the same sheet</li><li>Naming the cell needs row numbers, which live in the sibling's loop</li><li>ISO text is visible and editable in the rule builder before anything is imported</li></ul> |

Keep converting, as implemented.

### 9. Target an older release

The same fetch code and `ParsedRow` type are on `release_26.0` and `release_26.1`; `release_25.1` passed one year on 2026-12-12. The three source files differ between 26.0 and 26.2 by about 125 changed lines.

| Pros | Cons |
| --- | --- |
| <ul><li>Galaxy policy is the oldest supported branch with the bug</li><li>This branch does not edit the rewritten loops, so its own port would be easier than the sibling's</li></ul> | <ul><li>The sibling cannot move without conflicts, and the two fixes only finish the story together</li><li>The 26.0 files differ in the functions this branch calls into; a port is new work and new merge-forward conflicts</li><li>Not a crash or data loss on a path with no workaround: TSV works</li></ul> |

Keep `release_26.2`, the base agreed with the sibling.

### 10. Browser check or an `.xlsx` browser test

The plan notes the browser view was never checked. Reviewers read the client code (`fetchWorkbooks.ts`, `sheet/workbooks.ts`, `SampleSheetGrid.vue`) and found it treats cells as strings; nothing was run.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes a gap the plan names</li><li>The existing browser tests upload TSV only</li></ul> | <ul><li>The client sends the file to the server and shows what comes back; the API test covers that exchange</li><li>A Selenium `.xlsx` variant repeats the API test more slowly</li></ul> |

Not a scope change. A one-time manual upload of an `.xlsx` with numeric names is worth doing as validation before hand-off, and would also cover the check scope 3 needs.

### 11. Share the duplicated test helper

`_typed_cells_workbook_base64` is in two test files, and the sibling adds its own `_xlsx_base64` to the same two.

| Pros | Cons |
| --- | --- |
| <ul><li>One helper instead of three or four</li></ul> | <ul><li>Doing it on either branch conflicts with the other</li></ul> |

Follow-up after both land.

### 12. Contract to the plan's fetch-only fix

Drop the sample sheet conversion, header cells and the existing-collection CSV fix.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest diff</li></ul> | <ul><li>The plan asks to check sample sheets, and they had the bug</li><li>Removes fixes that are done, tested and reviewed</li></ul> |

Not recommended.
