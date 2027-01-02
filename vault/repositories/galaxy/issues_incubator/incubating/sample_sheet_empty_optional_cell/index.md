---
related_records: galaxy/branches/sample_sheet_empty_optional_cells_26_2
---
# Empty cells in optional columns stop the import of a sample sheet from text

From 25.1 to `dev`, one empty cell in an optional number, yes or no, allowed values or sample column stops the import of a pasted or uploaded text table, with an error that doesn't say why. The same table works as an Excel file. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).

Work in the same files, not fixing it: [`sample_sheet_table_headers_26_2`](../../../branches/active/sample_sheet_table_headers_26_2/index.md) and [`fetch_import_failures_26_2`](../../../branches/active/fetch_import_failures_26_2/index.md). The gap was first noted in [`workbook_numeric_cells_26_2`](../../../branches/merged/workbook_numeric_cells_26_2/index.md).
