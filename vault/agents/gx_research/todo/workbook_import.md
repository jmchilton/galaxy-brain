# Component - Workbook Import

Spreadsheet (XLSX/CSV/TSV) import for both the fetch workbooks (`galaxy/tools/fetch/workbooks.py`) and the sample sheet workbooks (`dataset_collections/types/sample_sheet_workbook.py`), on top of the shared `dataset_collections/workbook_util.py`. Cover template generation as far as it shapes what comes back (header titles, help cells beside the data, data validation), then the parse path: which worksheet is read, header-to-column-target inference, which rows are read, how cell values are typed by the Excel reader versus the CSV reader and where each parser converts them, what the parsed models accept, how errors reach the user, and how the client consumes parsed rows (rule builder, sample sheet grid, joining rows to an existing collection by identifier). Say where the two parsers and the plain and existing-collection sample sheet routes differ, and which tests cover each layer. Leave out sample sheet collection modelling and tool execution, and the fetch job itself.

## Why

Workbook parsing has no note of its own: `Component - Data Fetch` gives it a few lines, and `Component - Collections - Sample Sheets Backend` lists the endpoints and file formats but not how rows and cell values are read. Two concurrent bug fixes and the workbook import field guide all depend on it.

## Requested by

- vault/repositories/galaxy/branches/merged/workbook_numeric_cells_26_2/index.md: how typed Excel cells flow through both parsers into models, validation and the client.
- vault/repositories/galaxy/branches/merged/workbook_blank_rows_26_2: which rows are read, skipped or rejected, where generated help cells sit relative to read columns, and size limits.
- vault/repositories/galaxy/branches/merged/workbook_wide_sheets_26_2: what the Excel and text readers load and keep per cell, the row shape they hand both parsers, and how memory follows sheet width and row count.
- vault/repositories/galaxy/branches/active/import_checksum_columns_25_1/: which column titles become which checksum types, how repeated columns are named (`type`, `type_1`) and split across two links, and how the rule builder and sample sheet grid turn them into request keys.
- vault/repositories/galaxy/branches/active/sample_sheet_table_headers_26_2/: how each parser treats the header row (which titles it compares or skips, where an Excel header ends) and what a table without a header loses.
- vault/repositories/galaxy/branches/active/sample_sheet_empty_optional_cells_26_2/: what an empty or space-only cell becomes per column type in each parser and reader, and what the server's value check then accepts.
