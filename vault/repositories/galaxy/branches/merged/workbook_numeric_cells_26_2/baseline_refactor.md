Run via Claude Fable 5.2.

One refactor commit now sits right after the baseline tests: it replaces `_normalize_rows` in `sample_sheet_workbook.py` with the single per-cell pass (`_match_rows_to_column_types` / `_typed_column_value`) for text files only, with no behavior change, and the fix commits were rewritten on top of it to end at the same tree.

## What moved to the base

The branch's last commit, `0d1b06d8fee` "Read each sample sheet cell once, by its column's type", mixed two things: a restructuring of code that exists on the base, and a small Excel behavior change. The restructuring applies to the base on its own, so it is now the second commit, `4c0d6e55e20`:

- `_normalize_rows` walked every column definition for every row and converted `int`, `float` and `boolean` cells in three inline branches. It is replaced by `_match_rows_to_column_types`, which walks each row once and hands each cell of a typed column to `_typed_column_value`.
- `_is_text_column` and `_TYPED_COLUMN_TYPES` name which columns are typed.
- `_boolean_from_text_file_text` holds the text-file boolean rule (`string_as_bool` / `string_as_bool_or_none`).
- `parse_workbook` still calls the step only when `not workbook.typed`, so Excel files are not touched at this commit.

Only `sample_sheet_workbook.py` changes in that commit (46 lines in, 46 out). `workbook_util.py`, fetch `workbooks.py` and both `_load_row_data` loops are untouched by it.

## How the fix commits changed

The final tree is byte-identical to the old head (`8aa323614939a51337252489311b98964cf30f56` before and after). Every commit keeps the test files and the other source files of its original; only `sample_sheet_workbook.py` differs at the intermediate commits, where each fix is now expressed in the per-cell structure.

| New | Was | Change |
|---|---|---|
| `b76241f1f50` Baseline tests ... | same commit | Untouched. |
| `4c0d6e55e20` Refactor: read each text sample sheet cell once, by its column's type | new | The refactor above. |
| `dd7bd567331` Read numbers, dates and booleans in Excel workbooks as text in text columns | `855cc813e49` | Adds the Excel branches to `_match_rows_to_column_types` in place of a separate `_text_columns_to_text` pass. Message kept. |
| `7bade97156c`, `a1596944f8f` | `1af7240ae38`, `3c2ae7bf28f` | Same diffs. |
| `5e732976154` Give text workbooks for an existing collection typed column values | `ec4d8cc5a81` | Now a two-line diff that drops an `if workbook.typed:` guard. Message kept. |
| `75617175909` Convert fetch workbook cells to text in a step of its own | `2b7541591d9` Name the step that matches sample sheet rows to their column types | Its sample sheet half is already in the refactor, so only the fetch `text_rows` line is left. Message rewritten. |
| `c0c8c534a58` Read typed sample sheet columns from Excel as from text files | `71e68c2093c` | Adds `_is_cell_of_column_type`, `_boolean_from_excel_text` and the choice of boolean reader. Message kept. |
| `75f1d7c8300`, `89f3f8b5018` | `9f39a275200`, `1980d7ae1e0` | Same diffs, except template formatting uses `_is_text_column` from the start. |
| `769cb543655` Keep an empty Excel cell in a required boolean column empty | `0d1b06d8fee` | What is left of it: `_boolean_from_excel_text` raises `ValueError` and no longer returns the text, plus its test. Message rewritten. |

No commits were squashed or reordered; the count went from 10 to 11.

## Checks

Tests are `pytest -p no:postgresql -q test/unit/app/tools/test_fetch_workbooks.py test/unit/data/dataset_collections`, run at every commit:

| Commit | Passed |
|---|---|
| `b76241f1f50` | 149 |
| `4c0d6e55e20` | 149 |
| `dd7bd567331` | 173 |
| `7bade97156c` | 180 |
| `a1596944f8f` | 169 |
| `5e732976154` | 169 |
| `75617175909` | 169 |
| `c0c8c534a58` | 176 |
| `75f1d7c8300` | 180 |
| `89f3f8b5018` | 180 |
| `769cb543655` | 181 |

- ruff, black and isort are clean on the changed files at every commit, and mypy reports the same count for `sample_sheet_workbook.py` at each as at the old head.
- A differential script ran `parse_workbook` and `parse_workbook_for_collection` over one corpus of CSV, TSV and Excel sheets (ten columns covering every column type, optional and required, about 30 cell values each, and a short row) against the base and against each original commit. The refactor commit gives the same rows and the same errors as the base for all three formats, and each rewritten fix commit gives the same results as the commit it replaces.
- The backup ref `backup_before_baseline_refactor` points at the old head `0d1b06d8fee`. Nothing was pushed.

## One caveat

The refactor commit is not identical to the base when two column definitions share a name. The base applied each definition in turn to the same cell; the per-cell pass looks a column up by name, so the last definition wins. The old head already behaved this way, so the final behavior is unchanged; it just starts at the refactor commit now. Nothing validates column names for uniqueness at parse time, and rows are keyed by name, so such a sheet already loses a column.
