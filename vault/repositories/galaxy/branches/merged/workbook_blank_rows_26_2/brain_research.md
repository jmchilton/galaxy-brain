```yaml
documents:
  - path: vault/projects/galaxy_field_guides/blockers/workbook_blank_rows.md
    why: The plan; reproductions, wanted behavior, and the trailing row and help text hazards.
  - path: vault/repositories/galaxy/branches/active/workbook_numeric_cells_26_2/index.md
    why: Sibling branch on the same parsers; it owns cell value conversion and leaves the row loops to this branch.
    load_when: Before editing either parser, and when checking the two branches merge.
  - path: vault/projects/galaxy_field_guides/blockers/workbook_numeric_names.md
    why: The sibling's scope; typed XLSX values and why the shared Excel reader must not convert them.
    load_when: Deciding what counts as an empty cell.
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: Sample sheet workbook endpoints, the XLSX and CSV readers, and the unit and API tests for them; says nothing about row handling.
    load_when: Changing the sample sheet loop or testing it.
  - path: vault/research/Component - Data Fetch.md
    why: Fetch workbook generate and parse endpoints and their test file; a short section, nothing about row handling.
    load_when: Locating the fetch parser's API and tests.
  - path: vault/projects/galaxy_field_guides/guides/workbook-import/OUTLINE.md
    why: How users fill and upload these sheets; lists the silent stop at a blank row as a known mistake.
    load_when: Judging the wanted behavior and error wording.
  - path: vault/repositories/galaxy/branches/merged/workbook_import/pr_description.md
    why: Browser tests that upload filled-in workbooks through the wizard into the same fetch parser.
    load_when: Deciding which tests besides the unit tests the change can affect.
  - path: vault/research/Component - UI Error Handling.md
    why: How a backend MessageException reaches the client.
    load_when: Raising the error for a row with values but no link.
research_requests:
  - vault/agents/gx_research/todo/workbook_import.md
```
