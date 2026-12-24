# Implementation debrief

Since this was written the branch was rebased three times: head is `c75c5e791bd` on the parent at `381cb084ddf`. Two cell-count tests gained an `isinstance` check and an annotation for mypy, and the fetch `_load_row_data` now fills in the columns a short text line lacks, as the parent does. See the [polish debrief](polish_debrief.md). No GitHub issue exists; that was not an instruction from John.

**STATUS: READY.** Implements [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md) on top of `workbook_blank_rows_26_2` at `d19f6b3acf9`. Head `0323d8b6f29`, three commits (baseline tests, a refactor, the fix), pushed to `jmchilton`. Hardened once; the scope evaluation says keep the scope. No GitHub issue and no PR.

## What it does

Workbook parsing memory now follows the filled cells in mapped columns, not rows times sheet width.

- The readers' `iter_numbered_rows` takes the mapped column positions and gives each row holding only those columns.
- `read_data_rows` takes the column names by position and returns each row by column name. Both parsers used to do that renaming themselves with the same loop.
- `iter_rows` is gone from the reader protocol and both readers.
- Rows and errors are the same as on the parent, for xlsx and text workbooks in both the fetch and sample sheet parsers.

## Measurements

One filled cell per row, recognized titles in the first and last columns, run under `ulimit -v 4000000`. Peak resident memory of the whole process; a two-cell sheet costs 267 MB (fetch) and 191 MB (sample sheet) by itself.

| Sheet | Parser | Parent `d19f6b3acf9` | This branch |
|---|---|---|---|
| 2,000 columns, 5,000 rows | fetch | 1.0 s, 361 MB | 0.3 s, 274 MB |
| 16,000 columns, 2,000 rows | fetch | 2.6 s, 532 MB | 0.5 s, 288 MB |
| 2,000 columns, 5,000 rows | sample sheet | 1.0 s, 277 MB | 0.4 s, 202 MB |
| 16,000 columns, 2,000 rows | sample sheet | 2.8 s, 457 MB | 0.6 s, 213 MB |

The plan measured `release_26.2` at 23.9 s and 2.5 GB for the first sheet, and out of memory at 6 GB for the second.

## Decisions for John

- **A function-level `import tracemalloc` in `test_fetch_workbooks.py`.** At the top of the file it sits on the line where `workbook_numeric_cells_26_2` adds an import, and the two branches conflict. It can move up once either lands. Say if you would rather have the top-level import and a one-line conflict.
- **The memory test is a ratio, not a count.** It compares the `tracemalloc` peak of parsing a 10 column and a 300 column sheet of 1,500 rows and allows 1.5. The ratio is about 1.05 here and about 3.2 on the parent. The plan prefers counting cells; a count cannot see a reader that builds wide rows and narrows them.
- **Cost that still follows sheet width, left alone:**
  - openpyxl loads every filled cell.
  - The header row costs one cell and one title check per column, about 20 MB for 16,000 columns.
  - The text reader parses each whole line, one at a time.
- **No column limit.** It would reject sheets that load today.
- **Private `Worksheet._cells`** is still how the Excel reader works. That question belongs to the parent.

## Sibling branch `workbook_numeric_cells_26_2`

Its head `09f871346b2` merges with `0323d8b6f29` in either order with no conflicts, and both merged trees pass 221 unit tests. It converts values by column name after `_load_row_data` returns, so the readers' row shape does not reach it. It is parked on a scope decision, so its head may move.

## Validation

- `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/`: 171 passed at the head, 170 at each earlier commit.
- The baseline tests pass on the parent's `lib`. The memory test fails there at its assertion.
- 9,000 generated workbooks (normal review) and 6,000 more (code quality review) gave the same rows and errors on this branch and the parent, across both parsers in xlsx, tsv and csv. Most text cases were rejected at delimiter detection on both sides; about 2,000 and 1,300 cases reached the readers.
- `make format` clean. `mypy` on the three changed modules reports nothing in them.
- Not run: API and Selenium tests. CI has not been seen.

## Hardening

- [Normal review](subagents/normal_review.md): no correctness problems; four structural points taken, including removing `iter_rows`.
- [Test challenges](test_challenges_debrief.md): replaced a reader-level test; its replacements were later dropped as they passed by construction.
- [Codex review](codex_review.md): no defects; the memory test and a shared test helper came from it. Codex reviewed a pasted diff, since it cannot run git in its sandbox here.
- [Code quality review](thermo_nuclear_review.md): `read_data_rows` returns rows by name.
- [Baseline refactor](baseline_refactor.md): that change became its own commit ahead of the fix.
- [Scope evaluation](scope_evaluation.md): keep the scope.

## Follow-ups

- Some fetch header combinations make `parse()` raise a bare `AssertionError` or a pydantic `ValidationError` instead of a `RequestParameterInvalidException`. Seen by the normal review, not reproduced since, and the same on the parent.
- Move `import tracemalloc` to the top of the test file once either workbook branch merges.

## Snapshot

```
created .../differential-review/snapshots/20261224T151545Z-hardening-0323d8b6f297.json
  hardening @ 0323d8b6f297 vs workbook_blank_rows_26_2 (merge-base d19f6b3acf95)
  since 20261224T145850Z-implementation-428b02e66643:
    commits: 0 same, 0 rebased, 2 changed, 1 new, 0 dropped
    hunks:   5 carried, 6 changed, 4 new, 4 dropped
    changed 3d5186b45d67 Baseline tests for workbooks with many unrecognized columns (3 differing hunks)
    new     394a8b44f224 Have read_data_rows name the values of workbook rows
    changed 0323d8b6f297 Read only the mapped columns of a workbook (5 differing hunks)
```
