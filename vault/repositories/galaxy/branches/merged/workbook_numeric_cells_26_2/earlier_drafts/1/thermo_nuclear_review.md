Run via Claude Fable 5.2.

# Thermo-nuclear code quality review

The review found no structural regression and two things worth changing, both fixed in `ef5e3212105`. The sample sheet parsers ran the same two passes one after the other in two places; one function now picks the pass that applies. The fetch parser converted cells inside another call's arguments; that is now a step of its own. Four further comments were left alone, three of them because the fix sits in code the sibling branch owns.

Not acted on:

- **Convert each cell as it is read.** The cleanest design converts inside the row loops, so `_load_row_data` returns what its `ParsedRows` annotation says and the post-passes go away. Both loops belong to `workbook_blank_rows_26_2`, so this is left for after both branches land.
- **`_cells_to_text` takes `Sequence[Mapping[str, Any]]`.** The loose type is there because fetch `_load_row_data` is annotated as returning text rows while holding typed cells. The fix is that function's return type, which is its signature and off limits here.
- **One shared row-conversion helper for both parsers.** The fetch version converts every cell into a new list; the sample sheet version converts in place and skips typed columns. A shared helper would need an optional "keep these columns" parameter to serve one caller. Two short direct functions over the shared `cell_value_to_text` are clearer.
- **Duplicated `_typed_cells_workbook_base64` in two test files.** The sibling adds its own `_xlsx_base64` to the same two files. Sharing one now would conflict with it. Worth one helper in `galaxy.model.unittest_utils` once both land.

## Details

Scope: `git diff fe84c387a65..1a26534b837`, eight files, 315 added lines. The three `lib` files stay at 669, 455 and 489 lines, so no file-size concern.

### Acted on

1. **Two sequential passes that are really alternatives** (`sample_sheet_workbook.py`, `parse_workbook` and `parse_workbook_for_collection`). Both functions ran:

   ```python
   if not workbook.typed:
       _normalize_rows(rows, payload)
   _text_columns_to_text(rows, payload)
   ```

   `_text_columns_to_text` does nothing to a text workbook: every value is already `str` or `None`, and the values `_normalize_rows` just typed are skipped. So the reader had to work out that an unconditional call was a no-op in one of the two cases, and the three lines were copied into both entry points (the copy arrived with the Codex fix in `1a26534b837`). `_match_rows_to_column_types(workbook, rows, payload)` now states the model directly: a typed workbook gets its text columns turned into text, a text workbook gets its typed columns turned into types. Each entry point is one line. Behavior is unchanged; the 165 tests pass without edits.

2. **A pipeline step hidden in an argument** (`fetch/workbooks.py`, `parse`). The conversion was written as `_split_paired_data_if_needed(_cells_to_text(raw_rows), column_headers)`. It is now `text_rows = _cells_to_text(raw_rows)` on the line after the load, and the split call is back to one plain argument.

### Reviewed and left as is

- **`cell_value_to_text`** is a flat run of early returns, one per cell type, in the module that owns workbook reading. No canonical helper exists for this in `galaxy.util` or openpyxl. The order matters in two places (`bool` before `int`, `datetime` before `date`) and both are the standard subclass cases. The closing `str(value)` is a fallback for types openpyxl is not expected to return; it keeps the function total and I would not replace it with an error on a release branch.
- **`_duration_to_text`** is five lines for a rare cell type. It exists because `str(timedelta)` gives `1 day, 6:00:00`. Removing it would change behavior that tests pin down.
- **`_text_columns_to_text`** has one compound condition: skip a cell when its column is typed and the value is a number or boolean. Dropping the `isinstance` half would simplify it but would let a date in an `int` column through as a `datetime`, which the row model rejects with an unhelpful error. The condition earns its place.
- **`_TYPED_COLUMN_TYPES`** repeats what the `if`/`elif` chain in `_normalize_rows` already knows. A single table of per-type coercions would remove both, but `_normalize_rows` predates the branch and the gain is small.
- **`read_column_header_titles`** now reads header cells through `cell_value_to_text`. That is the right reuse; a second header-only conversion would have been the smell.
- **Tests** go through real workbooks and the parse functions, with direct calls to `cell_value_to_text` only for floats openpyxl cannot write. The parametrized tables are easy to scan. `parse_fetch_workbook` on the populator matches the neighbouring `download_fetch_workbook`.

### Checks

- `pytest -p no:postgresql -q test/unit/app/tools/test_fetch_workbooks.py test/unit/data/dataset_collections`: 165 passed.
- `ruff check`, `isort --check`, `black --check` on the two changed files: clean.
- `mypy` on the three `lib` files: 15 errors in those files, the same as before.
- `git merge-tree --write-tree HEAD jmchilton/workbook_blank_rows_26_2` (sibling at `a0b57e9ed27`): no conflicts, tree `ccb925050d5`. The same test command on the merged tree: 185 passed.
- Nothing inside either `_load_row_data`, their signatures, the lines that call them, or the end of `workbook_util.py` was edited. The baseline commit is still first and untouched.
- No security issues found.
