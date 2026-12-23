# Workbook import fails on numeric sample names in Excel files

Blocks the [workbook import guide](../guides/workbook-import/OUTLINE.md). Sibling: [workbook_blank_rows](workbook_blank_rows.md).

## Problem

Reproduced 2026-12-23 against `release_26.2` at `fe84c387a65` by calling `galaxy.tools.fetch.workbooks.parse` directly.

| Sheet | Result |
|---|---|
| `.xlsx`, `List Identifier` of 1 and 2 | `ValidationError`: `rows.0.list_identifiers` should be a valid string |
| `.xlsx`, `Name` of 1 | `ValidationError`: `rows.0.name` should be a valid string |
| `.xlsx`, identifier of 1.5, or a date | same `ValidationError` |
| `.tsv`, `List Identifier` of 1 and 2 | works, giving `"1"` and `"2"` |

Numbering samples 1, 2, 3 is normal in a lab. The same table works as text and fails as an Excel file.

## Cause

`openpyxl` returns typed values, but `ParsedRow` in `lib/galaxy/tools/fetch/workbooks.py` is `dict[str, str | None]`. What the user sees in the browser has not been checked.

## Behavior to aim for

- A whole number in a text column becomes the text the user sees, so 1 becomes `"1"`.
- Decide what to do with decimals, dates and booleans, and test it. Converting them or giving a clear error naming the cell are both reasonable.

## Watch for

- **Don't convert in the shared Excel reader.** `ExcelReadOnlyWorkbook.iter_rows` in `workbook_util.py` also feeds sample sheets, whose integer columns must stay integers.
- Check whether sample sheets have the same problem in identifier and text columns.
- Excel drops leading zeros from numeric cells before Galaxy sees them, so `001` typed as a number arrives as 1. That can't be recovered here.
