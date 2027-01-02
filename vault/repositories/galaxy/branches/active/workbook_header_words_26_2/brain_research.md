# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/workbook_headers_matched_loosely/debrief.md
    why: "What was reproduced and where, what the sample sheet route does with extra link and name columns, which parts sibling branches own, and the choices left open."
  - path: vault/repositories/galaxy/issues_incubator/incubating/workbook_headers_matched_loosely/proposal.md
    why: "The rule to implement, the sample sheet fix, both copies of the matcher and the shared specification. Check what it drops against the triage row below."
  - path: vault/projects/galaxy_field_guides/FINDINGS_TRIAGE.md
    why: "Row for findings 3 and 26: says the branch keeps `Sample name`, `Dataset name` and `Genome assembly` (a question for John), which the proposal's sketch drops."
    load_when: Before choosing the list of accepted names.
  - path: vault/repositories/galaxy/issues_incubator/incubating/workbook_headers_matched_loosely/header_spellings.md
    why: "Spellings that must keep working, by source, and others that people may use."
    load_when: Writing the matcher, its specification cases, or reviewing either.
  - path: vault/repositories/galaxy/issues_incubator/incubating/workbook_headers_matched_loosely/compare_rules.py
    why: "Tries the proposed rule on those spellings and on headers that must not match."
    load_when: Trying a rule before editing Galaxy.
  - path: vault/repositories/galaxy/issues_incubator/incubating/workbook_headers_matched_loosely/reproduce.py
    why: "Runs both workbook parsers on the misread headers."
    load_when: Writing parser tests or checking the fix.
  - path: vault/repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/implementation_debrief.md
    why: "Its 25.1 fix leaves name columns out of the sample sheet grid's extra columns, and it records how `SampleSheetGrid.vue` should merge into 26.2."
    load_when: Touching name columns or the grid, and before the merge check.
  - path: vault/repositories/galaxy/branches/active/import_checksum_columns_25_1/index.md
    why: "Open branch in the same import code; a fix for 25.1 to 26.1 would have to build on it."
    load_when: Checking merge forward, or if asked to backport.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/index.md
    why: "Open 26.2 branch that shows the server's reason in place of the JavaScript error, and changes the sample sheet grid and wizard."
    load_when: Before touching error handling, and before the merge check.
  - path: vault/repositories/galaxy/branches/merged/workbook_blank_rows_26_2/index.md
    why: "The merged rewrite of both row loops (#25538). In fetch workbooks the column types decide which rows count as data, so reclassifying a header changes that too."
    load_when: Changing either `_load_row_data` or what counts as a link or name column.
  - path: vault/repositories/galaxy/branches/merged/workbook_import/pr_description.md
    why: "Browser tests (`test_workbook_mapping.py`) and example sheets whose header mapping must not change."
    load_when: Deciding which tests besides the unit tests the change can affect.
  - path: vault/projects/galaxy_field_guides/guides/workbook-import/OUTLINE.md
    why: "What users are told about headers, including the renaming advice that this fix changes."
    load_when: Judging which headers people type; for follow-up on the guide.
  - path: vault/research/PR 19305 - Implement Sample Sheets.md
    why: "Map of the sample sheet parser, wizard, grid and the workflow editor's reserved-name check."
    load_when: Orienting in the client.
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: "Sample sheet workbook endpoints and tests; says nothing about Galaxy's own columns added after the workflow's."
    load_when: Writing server tests for sample sheets.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/test_challenges_debrief.md
    why: "Which sample sheet grid tests were worth keeping and how they mount the grid."
    load_when: Writing or judging a grid test.
research_requests: []
```

Gaps (no request queued for this branch):

- No note explains how headers become column targets, how the two parsers differ, or how the client uses parsed columns. `vault/agents/gx_research/todo/workbook_import.md` already asks for one; it isn't written.
- `proposal.md` still says `Sample name`, `Dataset name` and `Genome assembly` stop working. The later triage row recommends keeping them, says the branch does, and leaves it to John; treat the proposal as stale there.
