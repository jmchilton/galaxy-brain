# Brain research

Run via sonnet at high effort.

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_header_not_checked/debrief.md
    why: "What was reproduced on which versions, the choices left to the implementer, what is out of scope (Tab, Back, column validators) and which sibling branches overlap."
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_header_not_checked/proposal.md
    why: "The approach to implement: the header check in the parser, headerless tables from each source, pasted pairs, and sheets for an existing collection."
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_header_not_checked/reproduce_parser.py
    why: "Runs the uploaded-table parser on the bad headers, as text and Excel."
    load_when: Writing parser tests or checking the fix.
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_header_not_checked/reproduce_browser.py
    why: "The browser cases for uploaded, pasted and dataset tables."
    load_when: Writing component or E2E tests, or recording screenshots.
  - path: vault/repositories/galaxy/reviews/archived/25247/initial_review.md
    why: "The pasted-pair route: how auto pairing state reaches the grid, and that two-column pastes give rows without identifiers."
    load_when: Changing `toAutoPair`, `initialElements` or pasted pairs.
  - path: vault/repositories/galaxy/branches/active/workbook_header_words_26_2/implementation_debrief.md
    why: "Unmerged 26.2 branch that changes how the same parser reads extra headers and reports ignored columns; lists how it meets sibling branches."
    load_when: Choosing the base, editing the sample sheet parser, and the merge check.
  - path: vault/repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/implementation_debrief.md
    why: "Unmerged 25.1 fix to how pasted rows get identifiers in the same wizard and grid, and how it should merge into 26.2."
    load_when: Changing `uriRow` or pasted pairs, and before the merge check.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/index.md
    why: "Unmerged 26.2 branch that changes SampleSheetGrid.vue and the wizard: editable links, a check before sending, failed imports."
    load_when: Editing either component, and before the merge check.
  - path: vault/repositories/galaxy/branches/merged/workbook_blank_rows_26_2/index.md
    why: "The merged row reader (#25538): which rows are read or rejected, and the wizard showing a rejected workbook's message."
    load_when: Starting rows at the first line, or raising the new 400.
  - path: vault/repositories/galaxy/branches/merged/workbook_numeric_cells_26_2/index.md
    why: "Merged typing of cells by column type, which rows of a headerless table also go through."
    load_when: Testing Excel and text values, or header cells that are not text.
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: "Workbook endpoints, including the existing-collection route, and their tests; says nothing about header or row reading."
    load_when: Writing server tests.
  - path: vault/research/PR 19305 - Implement Sample Sheets.md
    why: "Map of the wizard sources, steps and grid; predates the pasted header check."
    load_when: Orienting in the client.
  - path: vault/research/Component - Auto Pairing.md
    why: "How pasted links are paired and named."
    load_when: Deciding which pasted pair tables go to the parser.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: "Test classes, smart components and screenshot conventions."
    load_when: Writing E2E tests.
  - path: vault/research/Component - UI Error Handling.md
    why: "How a backend MessageException reaches the client."
    load_when: Raising or showing the header error.
  - path: vault/projects/galaxy_field_guides/guides/sample-sheet-rnaseq/OUTLINE.md
    why: "A guide that has readers paste a plain list of links, which must keep working."
    load_when: Judging which headerless pastes change behavior.
research_requests:
  - vault/agents/gx_research/todo/workbook_import.md
  - vault/agents/gx_research/todo/sample_sheets_client.md
```

Gaps: no note says how either parser reads the header row, or how each client source turns a table into grid rows. The two pending requests cover both; neither note is written. One thing to know before comparing headers: for Excel, `read_column_header_titles` stops at the first empty cell of the header row.
