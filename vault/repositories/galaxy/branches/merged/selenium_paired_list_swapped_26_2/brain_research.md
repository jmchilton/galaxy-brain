```yaml
documents:
  - path: vault/repositories/galaxy/branches/merged/backport_24113_icon_listeners_26_2/implementation_debrief.md
    why: The work that added the failing test, the swap fix and the pair cell's `data-description` names; the test was only run under Playwright.
  - path: vault/repositories/galaxy/branches/active/selenium_workflow_tests/polish_debrief.md
    why: Dispatched `selenium.yaml` on the fork and saw this failure; links the run and says which failures a sibling `dev` run shared.
    load_when: Reproducing the failure or confirming the fix on fork CI.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Backend selection, `SmartTarget` waits and the known Selenium/Playwright API differences; it says nothing about how visibility differs between them.
    load_when: Changing the helper, selector or test.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How `navigation.yml` parameterized selectors such as `row._(index=...)` become `SmartTarget` waits.
    load_when: Changing the `list_wizard.row` selectors.
  - path: vault/repositories/galaxy/branches/active/issue_25617_sample_sheet_narrow_26_0/implementation_debrief.md
    why: Unmerged `release_26.0` work giving fitted AG Grid columns a minimum width and adding `set_window_size` to both drivers; touches the paired builder and will merge forward.
    load_when: The cause turns out to be column or window width.
  - path: vault/repositories/galaxy/branches/merged/backport_24113_icon_listeners_26_2/polish_e2e_tests_debrief.md
    why: Left-over recommendations for this test, including a shared upload helper for the three manual-pairing tests.
    load_when: Hardening the test.
  - path: vault/research/Component - History Panel Selection and Collection Builders.md
    why: The history selection to list wizard path and its Selenium helpers; leaves out the paired builder's internals and was verified on `dev`.
    load_when: The failure traces back to the helpers that open the builder.
research_requests:
  - vault/agents/gx_research/todo/e2e_backend_differences.md
  - vault/agents/gx_research/todo/client_ag_grid_tables.md
```
