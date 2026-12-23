```yaml
documents:
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: Column types (string, int, float, boolean, element_identifier), how row values are validated, the string character restrictions, and the four workbook endpoints.
    load_when: Deciding the text form of a value per column type, or checking both sample sheet parse routes.
  - path: vault/projects/galaxy_field_guides/blockers/workbook_blank_rows.md
    why: The sibling fix in the same files; its row loop changes must merge with the cell conversion here.
    load_when: Choosing where to convert, and reviewing for merge conflicts.
  - path: vault/repositories/galaxy/branches/active/workbook_blank_rows_26_2/index.md
    why: Shared base commit and ownership split with the sibling branch (it owns the row loops).
    load_when: Before editing either `_load_row_data`, and before pushing.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/marius_followups_2026-10-13.md
    why: The client joins parsed workbook rows to an existing collection by element identifier and rejects unknown ones, so identifier text has to match.
    load_when: Implementing or testing element identifier conversion for sample sheets.
  - path: vault/research/Component - Data Fetch.md
    why: Where fetch workbook generation and parsing sit in the import pipeline; only a short section on workbooks.
  - path: vault/projects/galaxy_field_guides/guides/workbook-import/OUTLINE.md
    why: The user workflow this fix unblocks, from template download through the rule builder.
    load_when: Judging error messages and user-visible behaviour for decimals, dates and booleans.
  - path: vault/repositories/galaxy/branches/merged/workbook_import/pr_description.md
    why: Which browser tests drive workbook upload into the rule builder; they use TSV inputs only.
    load_when: Deciding whether coverage beyond unit tests is needed.
research_requests:
  - vault/agents/gx_research/todo/workbook_import.md
```
