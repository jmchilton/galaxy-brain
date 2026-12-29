Run via claude-fable-5-2 at low effort.

Later hardening changed this: once `read_data_rows` returned rows by column name ([code quality review](thermo_nuclear_review.md)), the two tests added here passed by construction and were dropped. A memory test from the [Codex review](codex_review.md) guards row width instead.

I replaced the reader-shape test with two tests at `parse()` level that fail if a row is held as wide as the sheet, and removed a helper the baseline commit no longer used. Head moved from `428b02e6664` to `68a789f8744`; the branch is still two commits on `d19f6b3acf9` with the same messages and the `lib` change is untouched.

## Changed

- Dropped `test_readers_give_only_the_requested_columns_of_a_wide_sheet`. On the parent's `lib` it failed with a `TypeError` from the changed `iter_numbered_rows` signature, not at its assertion, and it tested the reader protocol directly.
- Added `test_parse_holds_only_the_recognized_columns_of_each_row_of_a_wide_sheet` (fetch) and `test_parse_holds_only_the_mapped_columns_of_each_row_of_a_wide_sheet` (sample sheet), each for xlsx and tsv, in the fix commit. Each parses a 400 column sheet with notes in every unrecognized cell and checks the size of the rows `read_data_rows` hands to the parser: 2 for fetch, 6 for the sample sheet.
- Removed `_wide_sheet_rows` from the baseline commit. Only the dropped test used it.

## Why the new tests

Before this, no test noticed a caller asking the reader for every column up to the last mapped one. That is the parent's behavior and the memory problem this branch fixes; the parsed rows are identical either way, so it cannot be seen in `parse()` output. The new tests wrap `read_data_rows` with a pass-through that records its rows. That is a monkeypatch, which I kept because the alternatives were a memory threshold or splitting `parse()` to take a loaded workbook, and the second is a larger change than a 26.2 fix should carry.

## Kept as they were

- The four baseline parse tests for 60 unrecognized columns (xlsx, tsv, short text row, orphan identifier) and the sample sheet one. They check parsed output only.
- The two cell-count tests in the baseline commit. They read openpyxl's private `_cells` through a wrapped loader. They are the only guard against going back to openpyxl's `iter_rows`, and counting cells is what the plan asks for.
- The one-line change to the parent's `test_parse_reads_xlsx_row_far_below_the_data`, which follows the new signature. It fails on the parent's `lib` with a `TypeError`; a signature change cannot fail any other way.
- No API or E2E tests added. Cell and row counts cannot be seen through the API, and the parsed output is already covered by unit tests in the files the parent branch uses for this.

## Checks

- At head: 174 passed in `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/`.
- At the baseline commit, with the parent's `lib`: 170 passed.
- Head tests on the parent's `lib`: the four new test cases fail at their assertion (`[400, 400] == [2, 2]` and `== [6, 6]`), plus the signature failure above.
- Mutations of head's `lib`, each reverted afterwards:

| Mutation | Tests that fail |
|---|---|
| Fetch caller asks for every column up to the last mapped one | the new fetch test, xlsx and tsv |
| Sample sheet caller does the same | the new sample sheet test, xlsx and tsv |
| Excel reader goes back to openpyxl's `iter_rows` | both cell-count tests (20,451 cells against a limit of 451 and 651) |
| Both readers return whole rows | all four new test cases and four others |

- black, isort and ruff are clean on both test files.

## Not covered

- A reader that builds a wide row and narrows it before returning. The text reader does this one line at a time, which is bounded by line length.
- Total memory of a parse. No test measures it; the numbers are in the commit message and the normal review.
