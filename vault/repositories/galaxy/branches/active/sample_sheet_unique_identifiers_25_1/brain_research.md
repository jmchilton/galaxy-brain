# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/debrief.md
    why: "What was reproduced on 25.1, where the fix belongs, sibling branches it meets, and open choices (naming style, single empty identifier). The branch takes only the sheet's names and its check."
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/proposal.md
    why: "The approach: strip the extension before numbering, skip taken names, name pairs pasted in two columns, refuse missing or repeated identifiers on Import and name rows by link."
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/reproduce_browser.py
    why: "The four browser cases with their file names and links."
    load_when: Writing tests or checking the fix in a browser. Note that pairs in two columns give an empty sheet on 25.1.
  - path: vault/repositories/galaxy/branches/active/import_checksum_columns_25_1/index.md
    why: "Open 25.1 branch that also changes SampleSheetGrid.vue. Its SampleSheetGridMetadata.test.ts mounts the grid in Jest on 25.1, which has no grid test of its own."
    load_when: Writing the grid tests, or before the git merge-tree check.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/index.md
    why: "Open 26.2 branch that adds a check before sending (missingLinksMessage) to the same grid and changes the wizard; the two will conflict on merge-forward."
    load_when: Designing the check and its message, and reviewing merge-forward.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/polish_e2e_tests_debrief.md
    why: "Selenium clear() on a sheet grid cell blurs the editor; it broke tests only once the grid closed cells on lost focus."
    load_when: Typing into grid cells from a Selenium test.
  - path: vault/repositories/galaxy/branches/active/issue_24532_user_deletion_refusal_25.1/implementation_debrief.md
    why: "Client setup and Jest on release_25.1: yarn, not pnpm; the vue-demi failure after --ignore-scripts; galaxy-bootstrap picks the wrong versions."
    load_when: Running client tests, or if every Jest test fails with hasInjectionContext.
  - path: vault/repositories/galaxy/branches/merged/issue_24469_collection_build_reset_selection_25.1/implementation_debrief.md
    why: "release_25.1 has no Playwright backend; its E2E tests were run with Selenium and Chrome."
    load_when: Writing or running the E2E test.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: "Test classes, smart components and waits. Written for newer code: ignore its Playwright parts on 25.1 and check helper names."
    load_when: Writing or reviewing the E2E test.
  - path: vault/research/Component - Auto Pairing.md
    why: "How guessNameForPair and the extension stripping name pairs, and the shared test spec."
    load_when: Numbering pair names or naming pairs pasted in two columns.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/test_challenges_debrief.md
    why: "Which sample sheet grid tests were worth keeping and why (stub only ag-grid, keep the real useAgGrid). For the grid as on 26.2."
    load_when: Judging tests.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/marius_followups_2026-10-13.md
    why: "What 26.2 does with identifiers: renames update element_identifier references, workbook reload joins rows by identifier."
    load_when: Merging forward, or if numbering names affects references or reload.
  - path: vault/research/PR 19305 - Implement Sample Sheets.md
    why: "Orientation for the wizard steps and the files of the sample sheet client."
  - path: vault/research/Component - Collections - Sample Sheets Backend.md
    why: "The element_identifier column type and how rows are keyed by identifier in both request paths."
    load_when: Deciding what the check must cover.
research_requests:
  - vault/agents/gx_research/todo/sample_sheets_client.md
  - vault/agents/gx_research/todo/client_ag_grid_tables.md
```
