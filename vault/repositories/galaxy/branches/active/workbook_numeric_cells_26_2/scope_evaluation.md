Run via Claude Fable 5.2.

**Recommendation: (b) expand, by one line.** An empty cell in an optional `int`, `float` or `boolean` sample sheet column should read as `None` from a text file, as it already does from an Excel file. Today it reads as `""`, and collection creation then rejects it with "` was not an integer as expected`", so a TSV or CSV sample sheet cannot leave an optional number or boolean blank. The change is `return None` in place of `return text` on the empty-optional line of `_typed_column_value`, a correction to the `_match_rows_to_column_types` docstring, and one test. It is in code this branch wrote and nothing in the sibling's loops. Nothing else changes: both earlier additions stay, including the template Text format, the target stays `release_26.2`, and every other open item is a follow-up or the sibling's. If John would rather not hold the branch for this, it is safe to send to review as it stands, with this as the first follow-up; nothing on the branch makes the text-file case worse than it is on `release_26.2`.

## Possible Decompositions

The branch is about 200 added lines in three `lib` files, 21 lines of API test support and about 310 lines of unit tests, in ten commits (`git diff fe84c387a65 0d1b06d8fee`). Commit hashes are those of `0d1b06d8fee` and may change if the history is reordered. No split is recommended here.

**One PR.** All commits as they are, baseline tests first.

**Baseline tests, then the rest.**

1. `b76241f1f50` alone: six tests that pass on `release_26.2` with no `lib` change.
2. Everything else.

**Reading, then templates (two PRs).**

1. Everything that changes how workbooks are read: `cell_value_to_text`, `_duration_to_text`, the header cell change, `_cells_to_text`, `_match_rows_to_column_types` and its helpers, with their tests and the API test.
2. Template formatting: `format_column_as_text`, `format_cell_as_text` and their four call sites, with the three `test_generated_workbook_*` tests and the fetch template test. This is `9f39a275200` plus the `_is_text_column` call sites from `0d1b06d8fee`. It depends on piece 1 only for `_is_text_column`, and is the one piece whose effect in real spreadsheet programs has not been seen, so it is the natural one to hold back.

**By bug (four PRs).**

1. Text workbooks for an existing collection get typed values (`ec4d8cc5a81`). It predates the branch and needs none of the new code, but the single-pass rewrite in `0d1b06d8fee` absorbed it, so landing it first means writing it as a plain `_normalize_rows` call on the old code.
2. Fetch workbooks: `cell_value_to_text`, the header cell change, `_cells_to_text`, the fetch unit tests, the API test and the `parse_fetch_workbook` populator. This is the bug the plan reports.
3. Sample sheets: `_match_rows_to_column_types`, `_typed_column_value`, the two boolean readers and their tests. Depends on 2 for `cell_value_to_text`. The recommended one-line addition belongs here.
4. Template formatting, as above. Depends on 3 for `_is_text_column`.

**Text columns, then typed columns (three PRs).** The original scope (`workbook_numeric_cells_26_2_alt_original_scope`, `ef5e3212105`) as the first PR, the typed-column agreement as the second, templates as the third. The second would have to be rebuilt on the two-pass code of the alt branch, since the working branch has since merged both passes into one.

## Scopes considered

### 1. As implemented

Excel cells holding numbers, dates, booleans and durations are read as text in every text column of fetch workbooks and sample sheets, and in header cells. In `int`, `float` and `boolean` sample sheet columns, Excel cells give the same values as a text file, except for empty cells and unrecognized boolean text. Generated templates format their text columns as Text.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers the plan, its "check sample sheets" item, and both additions from the first evaluation</li><li>Three reviews done; no open correctness finding</li><li>Merges cleanly with the sibling at `bbb2e889c9f`</li></ul> | <ul><li>The function that makes the two kinds of workbook agree documents one case where they do not, and that case is a failure for text files (scope 2)</li><li>The template format has not been opened in a spreadsheet program</li></ul> |

### 2. Empty optional typed cells read as `None` from text files (recommended)

In `_typed_column_value`, an empty cell in an optional `int`, `float` or `boolean` column returns `None` whichever kind of workbook it came from. Required columns and text columns are not touched.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes a real failure: a blank optional number in a TSV is rejected at collection creation, with a message that names no row or column</li><li>One line in a function this branch wrote; the branch already documents the gap</li><li>Only turns a rejected value into an accepted one, so no sheet that loads today stops loading</li><li>Matches the client, whose grid stores `null` for an empty optional typed cell</li><li>Also covers an Excel cell holding empty text (`=""`)</li></ul> | <ul><li>Predates the branch and is about text files, which the plan does not mention</li><li>A second scope change parks the branch for John's decision</li><li>A column's `default_value` is still not applied to a blank cell; that stays as it is</li></ul> |

<details>

Checked on `0d1b06d8fee` by parsing the same sheet as TSV and as `.xlsx`, with optional `int`, `string`, `boolean` and `float` columns left blank, then passing each value to `validate_column_value`:

| Column | TSV value | TSV validation | Excel value | Excel validation |
| --- | --- | --- | --- | --- |
| optional `int` | `""` | rejected | `None` | accepted |
| optional `float` | `""` | rejected | `None` | accepted |
| optional `boolean` | `""` | rejected | `None` | accepted |
| optional `string` | `""` | accepted | `None` | accepted |

The base branch behaves the same for TSV: `_normalize_rows` skipped an empty optional cell and left it `""`.

The client was read, not run. `SampleSheetGrid.vue` copies parsed rows into the grid as they arrive and `toApiRow` sends each cell back unchanged, so the `""` reaches the server. `parseSampleSheetValue` in `useSampleSheetGrid.ts` turns an empty optional typed cell into `null`, but only for a cell the user edits.

The rescope review listed this as needing a decision because "making them agree changes what text files accept". It does, in one direction only: more is accepted. That is unlike the boolean rule that was tried and reverted, which rejected sheets that load today.

What a re-scope would need: the one-line change, the docstring sentence "Empty cells are not made to agree" narrowed to required and text columns, one TSV test beside `test_parse_xlsx_empty_cells_in_typed_columns_stay_empty`, the unit tests rerun, and the merge check against the sibling's head repeated. The three existing reviews still apply. No baseline test pins `""` for this case, so the baseline commit does not change, though a baseline test pinning today's `""` could be added to it.

</details>

### 3. Empty cells agree everywhere

Make empty cells one value in every column, required and text columns included, in sample sheets and fetch workbooks.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the last documented difference between the two kinds of workbook</li></ul> | <ul><li>A blank required `string` cell loads from TSV today (`""` is a string) and fails from Excel (`None`); either direction changes what is accepted</li><li>Fetch rows use `""` and `None` interchangeably downstream, so there is nothing to fix there</li><li>Which cells count as blank is the sibling's subject</li></ul> |

Not recommended. Scope 2 takes the part that is a failure.

### 4. Text files read boolean cells strictly

Unrecognized text in a boolean column of a text file is left for validation, as it now is for Excel text, where today it is read as false.

| Pros | Cons |
| --- | --- |
| <ul><li>A typo such as `ture` stops being a silent false</li></ul> | <ul><li>Tried during the re-scope and reverted: an empty required boolean cell, `f`, `n` and `none` load as false today and would fail at creation</li><li>Needs a design decision on which spellings to keep, and probably a parse log warning in place of an error</li></ul> |

Follow-up, as a parse log warning for text that is read as false without being a false spelling.

### 5. Contract: take out the template Text format, or give it its own PR

Remove `9f39a275200` and the two template call sites, leaving generated workbooks in the General format.

| Pros | Cons |
| --- | --- |
| <ul><li>The only part of the branch whose effect has not been observed: no spreadsheet program is on the host</li><li>Self-contained, so it lifts out cleanly (see decompositions)</li><li>Generated files on a release branch would not change</li></ul> | <ul><li>It is the only thing that keeps `001` typed into Galaxy's own template, the loss the plan calls unrecoverable</li><li>If a program ignores the column format the result is today's behavior, so the failure mode is "no effect", not a broken sheet</li><li>The written XML is correct and tested: column style with `numFmtId="49"`, used range unchanged</li><li>The field guide starts from a downloaded template</li></ul> |

Not recommended. Keep it, and open one generated template in Excel, LibreOffice and Google Sheets before the PR is opened; that is validation, not scope. Known side effects in a Text column are that a typed formula stays literal text and Excel may show its "number stored as text" marker; both are acceptable in identifier and name columns. If the check shows a program mishandles the file, drop the commit then.

### 6. Contract: back to the original scope

Ship the alt branch: text columns only, without typed-column agreement or templates.

| Pros | Cons |
| --- | --- |
| <ul><li>Smaller diff, closer to the plan's wording</li></ul> | <ul><li>`"3"` in an Excel `int` column fails and `TRUE` in an `int` column passes as 1, both fixed and reviewed on the working branch</li><li>Discards the single-pass rewrite the code quality review asked for</li></ul> |

Not recommended.

### 7. Reject reserved sample sheet column names

A column definition named `dbkey`, `url` or `list_identifiers` shares its row key with the built-in column of that name.

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug the review found</li></ul> | <ul><li>Predates the branch and is not about cell types</li><li>Rejecting names is a model change that can break stored column definitions; keying rows differently is in the sibling's loop</li></ul> |

Follow-up, as its own issue through the issue queue. It needs a design choice.

### 8. Tighten `validate_column_value`: booleans in number columns, `nan` and `inf`

`True` passes as an `int` on API routes, and `float("nan")` passes as a `float` and serializes as `null`.

| Pros | Cons |
| --- | --- |
| <ul><li>Two small checks fix every route at once</li></ul> | <ul><li>`sample_sheet_util.py` is not otherwise touched; it validates API payloads, landing requests and stored collections</li><li>The workbook route already turns a boolean in a number column into text</li><li>`nan` text converts in text files on the base branch too</li></ul> |

Follow-up, as one small PR on the validator.

### 9. Convert each cell as it is read, inside the row loops

Move the conversion into both `_load_row_data` loops, so they return what their annotations say and `_cells_to_text` and the pass over finished rows go away.

| Pros | Cons |
| --- | --- |
| <ul><li>One pass, honest return types</li><li>Row numbers are at hand, so messages could name a cell</li></ul> | <ul><li>Not available: the loops belong to `workbook_blank_rows_26_2`</li><li>No change for users</li></ul> |

Follow-up after both branches land.

### 10. Identifier `0`, and rows judged blank

The numeric-name story is only complete when an identifier of `0` does not end the sheet. Which cells make a row blank is decided on raw cell values in the loops.

| Pros | Cons |
| --- | --- |
| <ul><li>Same user story as this branch</li></ul> | <ul><li>In the sibling's loops; the sibling already handles it and reported identifiers `1`, `0` and `2.5` read as text on the merge of the two branches</li></ul> |

The sibling's. The PR description should say the two land together.

### 11. Reject dates, durations and booleans in text columns with an error naming the cell

The plan allowed this in place of converting.

| Pros | Cons |
| --- | --- |
| <ul><li>No silent change from `1/15/2026` to `2026-01-15`</li></ul> | <ul><li>Excel and text files would differ for the same sheet</li><li>Needs row numbers, which live in the sibling's loop</li><li>The converted text is visible and editable before anything is imported</li></ul> |

Keep converting. A parse log note listing converted date cells is a possible follow-up after both land.

### 12. Target an older release

The same code is on `release_26.0` and `release_26.1`.

| Pros | Cons |
| --- | --- |
| <ul><li>Policy is the oldest supported branch with the bug</li></ul> | <ul><li>The sibling cannot move without conflicts, and the two fixes finish the story together</li><li>The branch has grown since the first evaluation, so a port is more work than it was</li><li>TSV is a workaround</li></ul> |

Keep `release_26.2`.

### 13. Browser check and spreadsheet program check

Upload an `.xlsx` with numeric names through the wizard, and open a generated template in real spreadsheet programs.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes the gap the plan names and the one open question on scope 5</li><li>Would also confirm the client path described under scope 2</li></ul> | <ul><li>Cannot be done on this host for the spreadsheet half</li></ul> |

Validation to do before the PR is opened, not a scope change.

### 14. Share the duplicated test helper

`_typed_cells_workbook_base64` is in two test files, and the sibling adds helpers to the same two.

| Pros | Cons |
| --- | --- |
| <ul><li>One helper in place of several</li></ul> | <ul><li>Doing it on either branch conflicts with the other</li></ul> |

Follow-up after both land.

### 15. Contract to the plan's fetch-only fix

Drop sample sheets, header cells and the existing-collection fix.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest diff</li></ul> | <ul><li>The plan asks to check sample sheets, and they had the bug</li><li>Removes work that is done, tested and reviewed</li></ul> |

Not recommended.
