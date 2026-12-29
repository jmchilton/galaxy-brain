Run via claude-fable-5-2 at low effort.

# Thermo-nuclear code quality review

Reviewed `git diff fe84c387a65...HEAD` on `workbook_blank_rows_26_2` at `0602af45566`. The branch passes the approval bar: no structural regression, no file near 1000 lines, and the shared `read_data_rows` helper removes duplication rather than adding it. I acted on five small findings (2, 3, 4, 6 and 7 below) and declined three (1, 5 and 8). The edits are uncommitted in the worktree and change no behavior.

## Not acted on

- **Move `IDENTIFYING_COLUMN_TYPES` into `rule_target_models.py` or `rule_targets.yml`** (finding 1). It is the better home, but a YAML attribute changes the API schema, and a plain move edits the import block the sibling branch also edits. Worth doing on `dev` after both branches land.
- **Skip the header row with `next()` instead of `if row_number == 1`** (finding 5). Saves one branch but splits the row numbering from the iteration. The current form matches the loops it replaced.
- **Share `_xlsx_base64` between the two test files** (finding 8). Two lines in different test trees. The test challenge already kept it.
- **Use a `_text_base64` helper in `test_sample_sheet_workbook.py`** (finding 8). The file already encodes text inline in four tests that predate the branch. Changing only the new ones would leave two styles.

No disagreement with the three behavior decisions. One cost of the first is recorded under finding 1.

## Details

### Verdict against the review rules

- **File size.** `workbook_util.py` 470 lines, fetch `workbooks.py` 500, `sample_sheet_workbook.py` 647. No concern.
- **Spaghetti growth.** Each `_load_row_data` lost two inline conditions and gained one call. The row rules now live in one function instead of two loops that had drifted apart.
- **Abstraction.** `read_data_rows` earns its place: two callers, one definition of blank, incomplete and the cutoff. Its three keyword arguments are the three things the callers differ on. Returning a list rather than a generator is right, because every incomplete row must be collected before the error is raised.
- **Code judo.** I looked for a reframing that removes a concept and did not find one. Pushing blank-row handling into `iter_rows` would hide the row numbers the error needs, and `iter_rows` is off limits for the sibling merge. Having the callers pass a predicate instead of column indexes adds a callable for no fewer concepts.

### Findings

1. **`IDENTIFYING_COLUMN_TYPES` is a hand-kept list in the fetch module.** (Boundary, not acted on.) Which target types identify a dataset is a fact about the target vocabulary, which lives in `rule_target_models.py` and `rule_targets.yml`. A new key added to `RuleBuilderMappingTargetKey` silently becomes metadata, and nothing prompts the author to decide. The two parsers also define "identifying" differently: fetch by column type, sample sheets by position. Both follow from the decision to judge blankness on identifying columns only, and the comment above the set explains it. Declined for the reasons above.

2. **Unstated invariant between two arguments of `read_data_rows`.** (Boundary, acted on.) The required column must be one of the identifying columns. If it is not, a row holding only the required cell is skipped as blank. Both callers satisfy this, but nothing said so. Added two lines to the docstring. I did not add a runtime check: both callers are in the same package and the check would be a new error path with no test.

3. **The cutoff condition did not read like its own docstring.** (Legibility, acted on.) `blank_row_count > BLANK_ROW_ALLOWANCE + len(rows) + len(incomplete_row_numbers)` made the reader work out that the two lengths are "the other rows". Now `other_row_count` is named and the test is `blank_row_count - other_row_count > BLANK_ROW_ALLOWANCE`, which matches "blank rows outnumber the other rows by more than the allowance".

4. **Three-way row classification written as two `continue` branches.** (Legibility, acted on.) A row is blank, incomplete or data. The loop now says so with `if` / `elif` / `else`, and the two `continue` statements are gone.

5. **Header skip costs a comparison per row.** (Nit, not acted on.) See above.

6. **`_incomplete_rows_message` had three branches for two shapes.** (Succinctness, acted on.) "and N more" is just one more item in the list. Appending it to `listed` leaves a single plural branch and a singular branch. The messages are byte-identical; `test_parse_reports_every_row_with_values_but_no_uri` and the `Row 3 has` tests pin them.

7. **Four copies of the same cell-writing loop in the tests.** (Duplication, acted on.) `_generated_list_workbook`, `_fetch_workbook_base64`, `_generated_workbook` and `_parse_for_collection_payload` each had the same nested loop. Each test file now has one `_write_rows(workbook, rows, first_row)`. It assigns `.value`, so a `None` clears a cell. That was the reason one copy differed from the others: `cell(value=None)` leaves an existing value in place. The helpers sit beside the existing ones in the middle of each file. Nothing was added at the end.

8. **Small test helper duplication across files.** (Nit, not acted on.) See above.

### What was checked

- Constraints: no edit to either `iter_rows`, `read_column_header_titles`, `_normalize_rows`, the three parse functions, `ParsedRow` / `ParsedRows`, or either `_load_row_data`. The only `lib` file touched is `workbook_util.py`, inside `read_data_rows` and `_incomplete_rows_message`.
- Sibling merge: the working tree merges with `workbook_numeric_cells_26_2` at `d2a0ce40053` with no conflicts (`git merge-tree` on a `git stash create` commit; index and stash untouched).
- Tests: `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/` pass, 155.
- `ruff`, `black`, `isort` clean on the three touched files. `mypy` reports nothing on the changed lines.
- Not run: the combined test suite on the merged tree, and API or Selenium tests.
