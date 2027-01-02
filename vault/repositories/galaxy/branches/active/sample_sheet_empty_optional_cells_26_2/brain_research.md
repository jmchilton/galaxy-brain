```yaml
documents:
  - path: vault/repositories/galaxy/branches/merged/workbook_numeric_cells_26_2/scope_evaluation.md
    why: Scope 2 is the numbers and yes-or-no part of this fix in `_typed_column_value`, with a TSV/Excel table and a test idea; empty required booleans must keep reading as false.
    load_when: Implementing or reviewing the parser change.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/marius_followups_2026-10-13.md
    why: Why the grid offers a blank choice and null for optional restricted and identifier columns, and how identifier renames reuse `parseSampleSheetValue`; has the client test setup.
    load_when: Changing or testing `useSampleSheetGrid.ts` and `SampleSheetGrid.vue`.
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: Column types, and the only validators a column can have (regex, in_range, length), which bounds the sheet's new validator check.
    load_when: Writing the "is empty text valid" rule on server and client.
  - path: vault/repositories/galaxy/branches/active/sample_sheet_table_headers_26_2/implementation_debrief.md
    why: Open branch on the same parser that sends pasted and dataset tables through it; lists its conflicts with neighboring branches.
    load_when: Before pushing, and when judging which sources reach the parser.
  - path: vault/repositories/galaxy/branches/merged/workbook_blank_rows_26_2/implementation_debrief.md
    why: The rule already in these files for emptiness, where 0 and False are values and whitespace is empty.
    load_when: Writing the parser's empty-cell check.
  - path: vault/repositories/galaxy/branches/merged/workbook_numeric_cells_26_2/test_challenges_debrief.md
    why: Where the parser tests live, how to run them, and which behavior they pin.
    load_when: Writing or reviewing tests.
research_requests:
  - vault/agents/gx_research/todo/workbook_import.md
  - vault/agents/gx_research/todo/sample_sheets_client.md
```
