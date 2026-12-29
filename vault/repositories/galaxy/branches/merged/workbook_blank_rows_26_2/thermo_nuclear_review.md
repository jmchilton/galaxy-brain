Run via claude-fable-5-2 at low effort.

# Thermo-nuclear code quality review (round 2)

Reviewed `git diff fe84c387a65...HEAD` on `workbook_blank_rows_26_2` at `b46628bcb25`, fresh after the re-scope. The branch passes the approval bar. I acted on one finding (1 below): the row classification in `read_data_rows` now checks the required cell first, which removes an unenforced precondition between two of its arguments. I declined five (2 to 6). The edit is uncommitted in the worktree and changes no behavior for the two existing callers.

## Not acted on

- **`ExcelReadOnlyWorkbook.iter_rows` no longer has a caller in `lib`** (finding 2). Only the text reader's rows still reach `read_data_rows` through `iter_rows`. Removing or reshaping it is off limits for the sibling merge. Worth collapsing the two iteration methods into one after both branches land.
- **`iter_numbered_rows` reads openpyxl's private `Worksheet._cells`** (finding 3). This is the re-scope's deliberate trade and the only way to meet the no-cell-creation property. It is recorded in `alts/original_scope.md`. I would add nothing to the code beyond the docstring it has.
- **Move `IDENTIFYING_COLUMN_TYPES` beside the target vocabulary** (finding 4). Still the better home, still blocked by the import blocks shared with the sibling and by the API schema if it becomes a YAML attribute. Follow up on `dev`.
- **Build each Excel row as a list instead of a dict** (finding 5). Shorter to read, but either allocates a row-wide list per valued cell or needs a `defaultdict` import that the merge constraint rules out.
- **Share the test helpers `_xlsx_base64` and `_write_rows` between the two test files** (finding 6). Needs a new import in both test files, which collide with the sibling.

No disagreement with the three behavior decisions. Finding 4 records the cost of the first: fetch defines "identifying" by column type and sample sheets by position.

## Details

### Verdict against the review rules

- **File size.** `workbook_util.py` 494 lines, fetch `workbooks.py` 507, `sample_sheet_workbook.py` 647. No concern.
- **Spaghetti growth.** Each `_load_row_data` lost its inline header skip and stop condition and gained one call. The row rules live in one function. The re-scope deleted the blank-row cutoff and its counter instead of tuning them, so `read_data_rows` is shorter than in round 1.
- **Abstraction.** `iter_numbered_rows` earns its place. The error needs sheet row numbers, and a reader that leaves rows out is the only one that can supply them. The default on the protocol keeps the text reader untouched. The contract "rows holding no values may be left out" is loose, but its one consumer skips blank rows anyway, so both readers satisfy it without a flag.
- **Code judo.** One move found and taken (finding 1). I also looked at dropping `_is_blank_row` in favor of `all(_is_empty_cell(...))`. That costs one check per identifying column on an empty text line, which breaks the stated bound, so the early `break` stays.

### Findings

1. **`read_data_rows` relied on a precondition its signature could not express.** (Boundary, acted on.) The loop asked "is the row blank on the identifying columns?" first and "is the required cell empty?" second. That is only right if the required column is one of the identifying columns, and the docstring had to say so. Asking about the required cell first makes the precondition disappear: a row with the required cell is data, and the identifying columns only decide between blank and incomplete for the rest. The loop is one `if` / `elif` with no `continue` for blank rows, and a data row now costs one cell check instead of a scan. An empty text line still costs one bounds check and an immediate `break`. The two docstring lines stating the precondition are gone.

2. **Two iteration methods, one of them dead for Excel.** (Structure, not acted on.) After this branch `ExcelReadOnlyWorkbook.iter_rows` is called by nothing in `lib`. The protocol now has `iter_rows` and `iter_numbered_rows`, and a reader has to know which one callers use. The clean end state is one method. See above for why not here.

3. **Private attribute access.** (Boundary, not acted on.) `self._workbook.active._cells` is not public openpyxl API. `load_workbook_from_base64` does not open the file read-only, so the attribute is there, and `test_parse_reads_xlsx_row_far_below_the_data` fails loudly if a later openpyxl renames it. The docstring says why `iter_rows` is avoided.

4. **`IDENTIFYING_COLUMN_TYPES` is a hand-kept list in the fetch module.** (Boundary, not acted on.) A new `RuleBuilderMappingTargetKey` silently becomes metadata. `_identifying_column_indexes` copies the set and adds `name` outside collections, which is the least code for that rule. The comment on the branch explains it.

5. **Excel row assembly.** (Succinctness, not acted on.) The dict of dicts followed by `values.get` over a range is two steps where a prefilled list would be one. See above.

6. **Duplicate test helpers across the two test files.** (Nit, not acted on.) See above.

7. **`_sniff_sample` change.** (No finding.) One condition, in the function that owns the sample, with the reason in the docstring. A blank line still ends the sample when it is the last line of the file.

### What was checked

- Constraints: the only file touched is `workbook_util.py`, inside `read_data_rows` (loop and docstring). No import changed. Nothing in either `iter_rows`, `CsvReaderReadOnlyWorkbook`, `read_column_header_titles`, the parse functions, either `_load_row_data`, or the tests.
- Sibling merge: the working tree merges with `workbook_numeric_cells_26_2` at `09f871346b2` with no conflicts (`git merge-tree` on a `git stash create` commit, exit 0; index and stash list untouched).
- Tests: `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/` pass, 162.
- `ruff`, `black`, `isort` clean on `workbook_util.py`. `mypy` reports nothing on the changed lines; its six errors in the file are on lines this branch does not own.
- Not run: the test suite on the merged tree, and API or Selenium tests.
