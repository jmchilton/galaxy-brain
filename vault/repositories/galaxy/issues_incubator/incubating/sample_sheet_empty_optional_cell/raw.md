# Empty cells in optional columns stop the import of a sample sheet

From finding 21 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2.rc1 by the project's Galaxy review of 2026-12-27.

- A sample sheet has an optional column for whole numbers. A table is pasted or uploaded as text, and a cell of that column is empty.
- The import fails with "Unknown error encountered while running your data import job, this could be a server issue or a problem with the upload definition..". A sheet with 0 datasets stays in the history.
- If only some cells are empty, the sheet shows "Invalid Number" in them, and **Import** can still be clicked.
- The same table works as an Excel file, and so does a sheet made from links only, with the cells left empty.
- The job says "Failed to collect job outputs:  was not an integer as expected".

The same gap was noted while #25540 was made, and left open there as a question for John: [scope evaluation](../../../branches/merged/workbook_numeric_cells_26_2/scope_evaluation.md), scope 2.

The [debrief](debrief.md) says what was checked beyond the finding.
