```yaml
documents:
  - path: vault/projects/galaxy_field_guides/blockers/workbook_wide_sheets.md
    why: The plan; measurements on both bases, cause, wanted behavior, how to test it, and what is out of scope.
  - path: vault/repositories/galaxy/branches/active/workbook_blank_rows_26_2/implementation_debrief.md
    why: Parent branch; the row rules that must not change, why the Excel reader reads openpyxl's private `_cells`, and `iter_rows` having no caller left in `lib`.
    load_when: Before changing either reader or `read_data_rows`.
  - path: vault/repositories/galaxy/branches/active/workbook_numeric_cells_26_2/implementation_debrief.md
    why: Sibling branch; it converts row values by column name after `_load_row_data` returns, changes `read_column_header_titles`, and is parked on a one-line scope decision.
    load_when: Choosing the row shape, and checking that the two branches merge.
  - path: vault/repositories/galaxy/branches/active/workbook_blank_rows_26_2/scope_evaluation.md
    why: Scope 9 is this change as the parent declined it; it names the row shape both `_load_row_data` loops and the sibling depend on.
    load_when: Designing what the readers take and return.
  - path: vault/repositories/galaxy/branches/active/workbook_blank_rows_26_2/test_challenges_debrief.md
    why: Which parent tests pin reader behavior, including the one direct `iter_numbered_rows` assertion, row numbers in both formats, and what stays uncovered.
    load_when: Changing the reader interface or writing the baseline and regression tests.
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: Sample sheet column definitions, workbook parse endpoints and their tests; nothing on how rows are read.
    load_when: Changing or measuring the sample sheet parser.
research_requests:
  - vault/agents/gx_research/todo/workbook_import.md
```
