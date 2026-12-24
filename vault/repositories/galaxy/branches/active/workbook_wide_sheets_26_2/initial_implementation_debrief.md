# Initial implementation debrief

Implements [workbook_wide_sheets](../../../../../projects/galaxy_field_guides/blockers/workbook_wide_sheets.md) on top of `workbook_blank_rows_26_2` at `d19f6b3acf9`. Head `428b02e6664`, two commits (baseline tests, then the fix), pushed to `jmchilton`.

## What changed

The workbook readers take the mapped column positions and give each row as a mapping holding only those columns. They used to give a tuple as wide as the last mapped column, and `read_data_rows` kept every one.

- `iter_numbered_rows(column_indexes)` replaces `iter_numbered_rows(num_columns)` on both readers, and `read_data_rows` and both `_load_row_data` functions follow.
- `iter_rows` is gone from the protocol and both readers. The parent left the Excel one without a caller.
- Rows and errors are the same as on the parent. An Excel row still holds `None` for an empty mapped cell, and a text row shorter than a mapped column still leaves that column out.

## Measurements

One filled cell per row, recognized titles in the first and last columns, run under `ulimit -v 4000000`. Peak resident memory for the whole process; a two-cell sheet costs 267 MB (fetch) and 191 MB (sample sheet) on its own.

| Sheet | Parser | Parent `d19f6b3acf9` | This branch |
|---|---|---|---|
| 2,000 columns, 5,000 rows | fetch | 1.0 s, 361 MB | 0.3 s, 274 MB |
| 16,000 columns, 2,000 rows | fetch | 2.6 s, 532 MB | 0.5 s, 288 MB |
| 2,000 columns, 5,000 rows | sample sheet | 1.0 s, 277 MB | 0.4 s, 202 MB |
| 16,000 columns, 2,000 rows | sample sheet | 2.8 s, 457 MB | 0.5 s, 213 MB |

The 20 MB left over on the 16,000 column sheet is the header row: openpyxl loads its 16,000 title cells and Galaxy checks each title once.

## Decisions

- **Row shape is a `dict` keyed by column position.** It keeps the difference between an empty Excel cell and a column missing from a short text row, which the output depends on.
- **No column limit.** The plan offered one as an alternative. It would reject sheets that load today and is not needed once rows are narrow.
- **Not changed:** openpyxl loading every filled cell, and the per-title work on the header row.

## Coordination with `workbook_numeric_cells_26_2`

Its head `09f871346b2` merges with `428b02e6664` in either order with no conflicts, and the merged tree passes 222 unit tests. It converts values by column name after `_load_row_data` returns, so the row shape does not reach it.

## Validation

- `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/`: 172 passed.
- The baseline commit's tests pass on the parent's `lib`. The reader test added with the fix fails there.
- `make format` clean. `mypy` on the three changed modules reports one error fewer than the parent.
- Not run: API and Selenium tests.

## Review

A [normal subagent review](subagents/normal_review.md) ran on the first version and found no correctness problems. Four structural points were taken.

## Snapshot

```
created .../differential-review/snapshots/20261224T145850Z-implementation-428b02e66643.json
  implementation @ 428b02e66643 vs workbook_blank_rows_26_2 (merge-base d19f6b3acf95)
  first snapshot: 2 commits, 5 files, 15 hunks
```
