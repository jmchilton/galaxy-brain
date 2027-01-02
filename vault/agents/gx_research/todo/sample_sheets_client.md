# Component - Collections - Sample Sheets Client

Cover how the client builds a sample sheet collection, from `SampleSheetWizard.vue` to the request. Include each source (remote files, pasted table, tabular dataset, uploaded workbook, existing collection, data landing if it shares the code), the row shape each hands `SampleSheetGrid.vue`, when auto pairing runs, and where element identifiers come from (`withAutoListIdentifiers`, `guessNameForPair`, unpaired files, typed cells, `element_identifier` columns that point at them). Then say what is checked in a cell and before sending, how rows become the fetch target or the collection create payload, and which tests cover each layer. Say how `release_25.1`, `release_26.x` and `dev` differ. Leave out grid sizing and binding (`client_ag_grid_tables.md`), workbook parsing (`workbook_import.md`) and the server model (`Component - Collections - Sample Sheets Backend`).

## Why

`PR 19305 - Implement Sample Sheets` only lists the client files, and `Component - Collections - Sample Sheets Backend` is about the server. Work on lost samples had to trace identifiers through the wizard and grid from the code.

## Requested by

- vault/repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/: where identifiers are made or left empty for each source, and what runs before the sheet is sent.
- vault/repositories/galaxy/branches/active/sample_sheet_table_headers_26_2/: which pasted and dataset tables go to the server parser or to `uriRow`, with and without a header, for single files and pairs.
- vault/repositories/galaxy/branches/active/sample_sheet_empty_optional_cells_26_2/: what each source puts in an untouched or cleared cell per column type, and which column rules the grid checks compared with the server.
