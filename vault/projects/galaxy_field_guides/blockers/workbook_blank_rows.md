# Workbook import silently drops every row after a blank one

Blocks the [workbook import guide](../guides/workbook-import/OUTLINE.md). Sibling: [workbook_numeric_names](workbook_numeric_names.md).

## Problem

Reproduced 2026-12-23 against `release_26.2` at `fe84c387a65` by calling `galaxy.tools.fetch.workbooks.parse` directly.

| Sheet | Rows in | Rows out | Message |
|---|---|---|---|
| Three samples | 3 | 3 | none |
| `.xlsx`, blank row after the first sample | 3 | **1** | none |
| `.tsv`, blank row after the first sample | 2 | **1** | none |
| `.xlsx`, second row has an identifier but no link | 3 | **1** | none |

Some sample sheets put blank rows between groups, such as [nf-core/oncoanalyser's example](https://github.com/nf-core/oncoanalyser/blob/20362dbcb24f8625e3266c3da0a811a3795e1c69/assets/samplesheet.csv). A survey of public tables on 2026-12-24 found few others. The reader gets part of their data and no sign that anything is missing.

## Cause

`_load_row_data` in `lib/galaxy/tools/fetch/workbooks.py` uses `break` at the first row whose link cell is empty. `_load_row_data` in `lib/galaxy/model/dataset_collections/types/sample_sheet_workbook.py` does the same when the first cell is empty. The second was found by reading the code and has not been reproduced. The fetch loop is also on `release_25.1`, `release_26.0` and `release_26.1`.

## Behavior to aim for

- Fully blank rows are skipped, wherever they are.
- A row with other values but no link is not dropped silently. An error naming the row number is the suggested behavior.
- Both parsers behave the same way.

## Watch for

- `break` may be what keeps a sheet with many formatted but empty trailing rows cheap to read. Check generated templates and a sheet with a large used range.
- Help text in the generated workbooks sits beside the data. Make sure those cells can't turn a blank row into an error.
