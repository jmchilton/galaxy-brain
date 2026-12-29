```yaml
documents:
  - path: vault/repositories/galaxy/issues/wip/25617/debrief.md
    why: Cause, origin commits, other users of PasteData and useAgGrid, and what was never checked in a browser; read it as dev-based, not release_26.0.
    load_when: Scoping which components to change.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/index.md
    why: "#24050 reworked SampleSheetGrid.vue and useAgGrid after 26.0 (live base release_26.2), so a fix to either will likely conflict when merged forward."
    load_when: Editing SampleSheetGrid.vue or useAgGrid.ts, or planning the merge forward.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/test_challenges_debrief.md
    why: How grid component tests were judged (stub only ag-grid-vue, keep the real useAgGrid) and when E2E was preferred; written against the later Vue 3 code.
    load_when: Writing baseline or regression tests.
  - path: vault/repositories/galaxy/branches/active/ag_grid_36/screenshot_debrief.md
    why: Which Playwright tests show each AG Grid table, for before/after comparison of sizing changes; test names and the runs are from dev.
    load_when: Checking the other grids or recording screenshots.
  - path: vault/research/PR 19305 - Implement Sample Sheets.md
    why: Orientation for the wizard steps and the SampleSheetWizard and SampleSheetGrid roles.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Screenshot and smart component conventions for E2E tests; says nothing about resizing the window.
    load_when: Adding or extending a Selenium/Playwright test.
  - path: vault/repositories/galaxy/reviews/active/25498/learning_galaxy.md
    why: The unmerged dev phone layout, including its compact breakpoint and mobile_viewport test option, neither of which release_26.0 has.
    load_when: Considering phone widths, or interaction with dev.
research_requests:
  - vault/agents/gx_research/todo/client_ag_grid_tables.md
```
