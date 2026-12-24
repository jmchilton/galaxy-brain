Run via claude-fable-5-2 at low effort.

**Recommendation: keep the scope as implemented.** The branch at `6489711b842` meets all three aims in the [plan](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md) for both parsers and covers each of its "watch for" items: the sample sheet parser is fixed and measured, and the result merges with `workbook_numeric_cells_26_2` at `09f871346b2` without conflicts. I looked for a modest expansion and did not find one worth taking. The costs that still follow sheet width are small and bounded (about 20 MB for a 16,000 column header row, one line at a time for text), and removing them means editing `read_column_header_titles`, which the sibling branch changes, or replacing how openpyxl loads the file. The one related bug the reviews turned up, wrong exception types from `parse()` for some header combinations, is in code this branch does not touch and has nothing to do with memory; it should be its own small branch. Nothing here needs a decision from John before review.

## Possible Decompositions

The diff `d19f6b3acf9..6489711b842` is 47 added and 72 removed lines in three `lib` files, plus 149 added lines of tests, in two commits. These are ways it could split; none is recommended here.

**One PR.** Both commits as they are, opened after the parent lands.

**Baseline tests, then the fix.**

1. `3d5186b45d6` alone: parse tests for sheets with many unrecognized columns and the two cell-count tests. No `lib` change; it passes on the parent.
2. `6489711b842`: the reader change, `read_data_rows` returning rows by name, and the memory test.

**Folded into the parent's PR.** The parent added `iter_numbered_rows(num_columns)` and this branch replaces its signature and removes `iter_rows`, which the parent left without a caller. Landing both as one PR means reviewers never see the intermediate reader. It makes the parent's PR larger and ties this fix to the parent's open points.

**Reader, then row shape.**

1. Baseline tests.
2. `iter_numbered_rows(column_indexes)` on both readers, `iter_rows` removed, and `read_data_rows` still returning rows by position. This is the memory fix and the memory test.
3. `read_data_rows` takes `column_names_by_index` and returns rows by name, removing the renaming loop from both `_load_row_data` functions. A refactor with no change in behavior or memory.

## Follow-ups

Recorded so they are not lost. None is recommended for this branch.

- Give `parse()` a `RequestParameterInvalidException` for the header combinations that now raise `AssertionError` or a pydantic `ValidationError` (scope 6). A small branch on `release_26.2`, after the sibling lands.
- Move `import tracemalloc` back to the top of `test_fetch_workbooks.py` once either workbook branch has merged.
- A column limit (scope 4), only if a real report shows the header row cost matters.

## Scopes considered

### 1. As implemented (recommended)

Both readers take the mapped column positions and give each row holding only those columns; `read_data_rows` returns rows by column name. `iter_rows` is removed from the protocol and both readers. Rows and errors are the same as on the parent.

| Pros | Cons |
| --- | --- |
| <ul><li>Memory follows filled cells in mapped columns: 16,000 columns by 2,000 rows goes from 532 MB to 288 MB against a 267 MB floor</li><li>Covers the fetch and sample sheet parsers, xlsx and text</li><li>Removes the method that caused the original problem on `release_26.2`, and a renaming loop duplicated in both parsers</li><li>Merges with the sibling in either order</li><li>Tests: cell counts, a memory ratio, and parse output for wide sheets</li></ul> | <ul><li>The header row still costs one cell and one title check per column</li><li>openpyxl still loads every filled cell first</li><li>Still reads openpyxl's private `Worksheet._cells`, inherited from the parent</li><li>The memory test is a threshold (1.5 against about 3.2 on the parent) and covers xlsx only</li></ul> |

<details>
<summary>Details: what is left over</summary>

- The plan asks that unrecognized columns cost "almost nothing". On the worst sheet Excel allows, the remainder is about 20 MB above the floor, all from the header row. That meets the aim in practice.
- Text workbooks have no memory test. A text reader that returned extra columns would fail every text test with a `KeyError`, and the text reader only ever holds one full line at a time, so the gap is narrow.
- `_cells` was put to John in the parent's scope evaluation. This branch adds no new private access; it narrows the existing loop.

</details>

### 2. Make the header row cost follow mapped columns too

Read titles from the cells the worksheet already holds instead of `worksheet.cell(1, index)` per column, and skip header inference work for titles nothing recognizes.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the last Galaxy-side cost that follows width</li><li>Small change in the same module</li></ul> | <ul><li>Saves about 20 MB and well under a second at Excel's column limit</li><li>`read_column_header_titles` is changed by the sibling, so this conflicts with it</li><li>Every title still has to be looked at once to know whether it is recognized, so the cost cannot reach zero</li><li>openpyxl has already created those 16,000 cells on load</li></ul> |

Not recommended. The saving is small and it breaks the clean merge the plan asks for.

### 3. Stop openpyxl loading every filled cell

Open the workbook in read-only mode or read the sheet XML as a stream, keeping only mapped columns as cells are parsed.

| Pros | Cons |
| --- | --- |
| <ul><li>The only way to cut cost for a sheet that is wide and filled, which this branch does not help</li><li>Would remove the need for `_cells`</li></ul> | <ul><li>The plan says this work does not change that cost</li><li>Read-only mode makes per-cell header reads slow and loses the direct cell access the parent's blank-row fix depends on; the parent's evaluation measured the public walk at 15 s and 450 MB for one far cell</li><li>Rewrites the reader under both sibling branches on a release branch</li><li>A filled wide sheet is a large file, so cost is proportional to input, which is not the bug reported</li></ul> |

Not recommended. It is a different design, for `dev` if ever needed.

### 4. Add a limit on columns

Reject a workbook whose header row is wider than some number of columns, in addition to or instead of narrow rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Bounds the header row cost and the text reader's line width</li><li>One check, easy to reason about</li></ul> | <ul><li>Rejects sheets that load today, with a new error on a release branch</li><li>Not needed once rows are narrow: the cost left is about 20 MB at Excel's own limit</li><li>Any number chosen is arbitrary; a wide metadata sheet with a few Galaxy columns is a reasonable thing to upload</li><li>Does nothing for a sheet with many rows</li></ul> |

Not recommended, in agreement with the implementation debrief. As a replacement for the fix it would be a contraction that leaves the per-row cost in place below the limit.

### 5. Narrow the text reader's lines as they are parsed

Avoid building the full list of fields for each line of a tsv or csv before picking the mapped ones.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes the "builds wide then narrows" gap two reviews pointed at</li></ul> | <ul><li>The `csv` module returns whole rows; doing otherwise means a hand-written parser that must match its quoting rules</li><li>The wide list lives for one row and is bounded by line length, which is input size</li><li>Measured peak for a 2,000 by 2,000 tsv is already halved (49 MB to 24 MB)</li></ul> |

Not recommended.

### 6. Fix the exception types `parse()` raises for some header combinations

The normal review noted that some fetch header combinations raise a bare `AssertionError` (the `assert collection_type in [...]` in `parse()`) or a pydantic `ValidationError` instead of a `RequestParameterInvalidException`, so the user gets a server error instead of a message. It is the same on the parent and on this branch.

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug in a file this branch edits, and reviewers like related bugs fixed together</li><li>Likely a few lines plus tests</li></ul> | <ul><li>Unrelated to memory and to the row readers; it is in header validation, which this branch does not touch</li><li>The combinations have not been enumerated, so the size is a guess</li><li>It edits `parse()`, where the sibling changes the lines after `_load_row_data`; a conflict is likely</li><li>Needs its own baseline tests, which would have to sit ahead of this branch's fix commit</li><li>This branch is already third in a stack; a mixed PR is harder to land</li></ul> |

Not recommended here. This is the expansion I weighed longest, given the default toward expanding. It loses because the bug is not in touched code in any useful sense, and because it would cost the clean merge with the sibling. It is the first follow-up.

### 7. Guard or replace the private `_cells` access

Reach the same cells through public API, or fall back when the attribute is missing.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the point a reviewer is most likely to question</li></ul> | <ul><li>The parent introduced it and its scope evaluation already weighed and declined this (its scope 2)</li><li>The public walk is what made wide and deep sparse sheets expensive in the first place</li><li>Deciding it here would make the child disagree with its parent</li></ul> |

Not recommended. If John decides against `_cells`, it is decided on the parent and this branch follows.

### 8. Contract: keep position-keyed rows and the renaming loops

Stop at the reader change; `read_data_rows` returns rows by position and both `_load_row_data` functions rename as before.

| Pros | Cons |
| --- | --- |
| <ul><li>Smaller diff in the two parser modules</li><li>Same memory result</li></ul> | <ul><li>Brings back the duplicated loop and makes two callers know the short text row rule</li><li>Diff size is not a reason to prefer it</li></ul> |

Not recommended. It is available as the "reader, then row shape" split above if a reviewer wants the refactor separate.

### 9. Contract: fix the fetch parser only

Leave the sample sheet parser asking for every column up to its last mapped one.

| Pros | Cons |
| --- | --- |
| <ul><li>The plan's measurements were on the fetch parser</li></ul> | <ul><li>Both parsers share the readers, so the signature change reaches the sample sheet caller regardless</li><li>The sample sheet parser showed the same cost when measured (457 MB to 213 MB)</li></ul> |

Not recommended.
