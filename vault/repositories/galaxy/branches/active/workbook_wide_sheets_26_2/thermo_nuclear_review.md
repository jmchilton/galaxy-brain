Run via claude-fable-5-2 at low effort.

I acted on three of the review's five points: `read_data_rows` now returns rows by column name, which removed the duplicated renaming loop from both parsers; the Excel reader works in one column numbering instead of two; and an import that made the branch conflict with `workbook_numeric_cells_26_2` moved into the one helper that uses it. Head moved from `104ec717db6` to `67a002096e3`. The branch is still two commits on `d19f6b3acf9` with the same messages, and the baseline commit `3d5186b45d6` is unchanged.

Not acted on:

- **The row type still has two shapes.** An Excel row holds `None` for an empty mapped cell and a short text row leaves the column out. The parsed output depends on that difference, so it has to stay. It is now seen only inside `workbook_util.py`.
- **The two "holds only the mapped columns" tests are weaker than they were.** A row can no longer be wider than the names asked for, so they pass by construction unless `read_data_rows` goes back to returning rows by position. The subagent kept them; I dropped them afterwards, which gave head `6489711b842`. A text reader returning extra columns now fails every text test with a `KeyError`, and the memory test covers the Excel reader.
- **The memory ratio test is a threshold test.** The plan prefers counting cells. It was added on purpose after the test challenge and its margin is wide (1.5 against about 3), so I left it.

## Details

Scope was `git diff d19f6b3acf9..HEAD` at `104ec717db6`: three `lib` files and two test files. No file is near 1,000 lines.

### 1. Both parsers repeated the same renaming loop (acted on)

`read_data_rows` returned rows keyed by column position, and each `_load_row_data` then walked its own position-to-name mapping to build rows keyed by name, with an `if column_index in row` check that existed only because a text row can be short. The position-keyed row was a type that two callers received just to convert it, and each had to know the reader's quirk to convert it correctly.

`read_data_rows` now takes `column_names_by_index` and returns rows by name. Both `_load_row_data` functions build that mapping and return the result. `MappedRow` no longer leaves `workbook_util.py`, and the short-row rule lives in one place.

- Key order and last-name-wins for duplicate names are the same as before, because both readers give a row's columns in the order they were asked for.
- Column positions come from title positions in both parsers, so they are unique.

### 2. The Excel reader converted column numbers twice (acted on)

It built a set of positions counted from 1 to test membership, then subtracted 1 to store each value. It now converts each cell's column once and tests against the positions as given.

### 3. The branch no longer merged with the sibling (acted on)

`104ec717db6` conflicted with `09f871346b2` in `test/unit/app/tools/test_fetch_workbooks.py`: this branch added `import tracemalloc` on the line where the sibling adds `from datetime import ...`. The earlier head `428b02e6664` merged cleanly, so the memory test brought the conflict in. The import now sits inside `_peak_memory_of_parsing_sparse_xlsx`, its only user. A function-level import is not the usual style, and it can move back to the top once one of the two branches has merged.

### 4. Two shapes for one row type (not acted on)

Covered above. Making the Excel reader leave out empty cells would change `{"name": None}` to a missing key in parsed xlsx rows.

### 5. Tests (not acted on)

- The cell-count test and its loader wrapper are written out in both test files. The files have no shared helper module, and the two differ in titles and limits.
- The spy tests and the memory test are covered above.

### Outside this diff

Left alone as the parent's or older code: `ReadOnlyWorkbook` is a `Protocol` that the readers also subclass, the Excel reader's docstring calls the class a protocol, and `read_data_rows` skips the header by row number.

### Checks

- 175 passed in `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/` at `67a002096e3`.
- 6,000 generated workbooks (fetch and sample sheet; xlsx, tsv and csv; short text rows, duplicate titles, stray cells below the data) gave the same rows, in the same key order, and the same errors on this head and on the parent's `lib`. About 1,300 of them produced rows; the rest were rejected identically on both.
- `git merge-tree --write-tree HEAD 09f871346b2` reports no conflicts, and the merged tree passes 225 tests in the same two paths.
- black, isort and ruff are clean on the four changed files. `mypy` run from `lib` reports nothing in the three changed modules.
- The probe on a 16,000 column, 2,000 row sheet under `ulimit -v 4000000`: 0.5 s and 288 MB peak, the same as before this review.
- Not pushed. Not run: API and Selenium tests.
