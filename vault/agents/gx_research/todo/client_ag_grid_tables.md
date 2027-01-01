# Component - Client AG Grid Tables

Cover the Galaxy client's AG Grid tables: the shared `client/src/composables/useAgGrid.ts` wrapper (lazy loading, theme, when it resizes and who supplies the resize function) and each grid built on it (`SampleSheetGrid.vue`, `DisplayCollectionAsSheet.vue`, `PairedOrUnpairedListCollectionCreator.vue`, `FetchGrid.vue`, `RuleGrid.vue`). Say how each sizes its columns and itself (fit to width, auto-size, minimum widths, what happens in a narrow panel), how rows are bound and cell edits get back to component state (validation, value setters, editors and renderers), and which unit and E2E tests and screenshots cover each. Say what differs per supported line: the AG Grid and Vue versions on each release branch and `dev`, and so what conflicts when a client fix is backported or merged forward; mark the AG Grid 36 upgrade as proposed if it hasn't merged. Leave out the `GridList` framework (`client_grids_and_filtering.md`), sample sheet modelling, workbook parsing (`workbook_import.md`) and compat-mode mechanics (`client_vue_compat_mode.md`).

## Why

No note covers these grids; `PR 19305 - Implement Sample Sheets` only lists `SampleSheetGrid.vue` in a file inventory. The facts about sizing, row binding and per-line differences are spread over branch debriefs, and several branches have now worked on this code.

## Requested by

- vault/repositories/galaxy/branches/active/issue_25617_sample_sheet_narrow_26_0/index.md: which grids fit columns with no minimum width on `release_26.0`, how that differs on later lines, and which tests show the grids.
- vault/repositories/galaxy/branches/merged/selenium_paired_list_swapped_26_2/index.md: how the paired list builder's grid sizes its `Dataset(s)` column and pair cell at the E2E window size, orders its rows in the DOM, and redraws them after pairing.
- vault/repositories/galaxy/branches/active/issue_25633_paired_names_narrow_26_2/index.md: per-column minimum widths, what re-fitting on grid width changes does to widths a user dragged, and how a cell renderer's text behaves in a narrow column.
- vault/repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/: how a value setter refuses a repeated value on `release_25.1`, and what runs, or skips, when an open cell is still being edited as the form is submitted.
