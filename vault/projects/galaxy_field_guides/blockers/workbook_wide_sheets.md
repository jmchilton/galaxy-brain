# Workbook parsing uses far too much memory on wide, mostly empty sheets

Found while testing [workbook_blank_rows](workbook_blank_rows.md). It does not block the [workbook import guide](../guides/workbook-import/OUTLINE.md). John has decided this is an ordinary memory bug to work on in public, not a security issue.

## Problem

Measured 2026-12-23 by calling `galaxy.tools.fetch.workbooks.parse` directly. Each sheet has a recognized title in its first and last columns, unrecognized titles between them, and one filled cell per row.

| Sheet | `.xlsx` size | `release_26.2` at `fe84c387a65` | `workbook_blank_rows_26_2` |
|---|---|---|---|
| 2,000 columns, 5,000 rows | 58 KB | 23.9 s, 2.5 GB peak | 0.8 s, 352 MB peak |
| 16,000 columns, 2,000 rows | 103 KB | out of memory at a 6 GB limit after 52 s | 2.6 s, 532 MB peak |

Memory should follow the number of filled cells, not rows times columns.

## Cause

- **On `release_26.2`:** `ExcelReadOnlyWorkbook.iter_rows` calls openpyxl's `iter_rows`, which creates a cell object for every position up to the last mapped column.
- **On `workbook_blank_rows_26_2`:** `iter_numbered_rows` no longer creates those cells, but it still builds a tuple as wide as the sheet for each row, and `read_data_rows` keeps them all in a list. This is most of what is left.

Both are in `lib/galaxy/model/dataset_collections/workbook_util.py`. The callers need only the mapped columns.

## Behavior to aim for

- Reading keeps only the cells in mapped columns, so unrecognized columns cost almost nothing.
- Accepted sheets give the same rows and the same errors as before.
- A test fails if memory or cell creation goes back to following sheet width. Prefer counting cells or checking what the reader returns over timing.

## Watch for

- The sample sheet parser uses the same readers. It has not been measured.
- `read_column_header_titles` stops at the first empty title, so width comes from the header row. A limit on columns is an alternative or an addition, but it would reject sheets that load today.
- openpyxl loads every filled cell before Galaxy reads any. This work does not change that cost.
- `workbook_numeric_cells_26_2` converts the values after they are read, including header cells. Check that the result merges with it.
