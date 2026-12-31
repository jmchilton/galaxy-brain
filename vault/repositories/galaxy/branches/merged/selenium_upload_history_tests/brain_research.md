```yaml
documents:
  - path: vault/projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md
    why: Per-commit notes on the four source commits (standalone, which backends passed, which selectors wanted a client id) and how sibling extractions were done.
    load_when: Scope evaluation, and writing the record of what differs from galaxy_ui_driver.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: v-g-tooltip blanks the native title on hover, which matters because the Spaces→Tabs row checkbox carries that directive and is selected by title.
    load_when: Settling or reviewing row_space_to_tab_checkbox and row_space_to_tab_label.
  - path: vault/repositories/galaxy/branches/merged/selenium_dataset_actions/polish_e2e_tests_debrief.md
    why: Selector choices made on the sibling branch, including using GCheckbox's data-test-id hook and waiting out reload overlays before screenshots.
    load_when: Hardening selectors and tests.
  - path: vault/repositories/galaxy/branches/merged/selenium_standalone_package/implementation_debrief.md
    why: What the parent changed under gxui's copies, including that UsesUploadActivity now comes with every GalaxySeleniumContext.
    load_when: Resolving cherry-pick conflicts, especially in test_user_activation.py and the upload helpers.
  - path: vault/repositories/galaxy/branches/merged/user_activation_register_masthead/implementation_debrief.md
    why: Choices behind test_user_activation.py (wait for login, mock email, example.org DNS flake risk) that the inactive-upload test extends.
    load_when: Implementing or reviewing the inactive user's upload test.
  - path: vault/repositories/galaxy/branches/merged/selenium_dataset_actions/implementation_debrief.md
    why: Shape of the hardened sibling (tests added by re-scope, selectors moved off layout and text, what to tell the standing branch to drop).
    load_when: Scope evaluation and the final debrief.
  - path: vault/projects/playwright/training_findings/26.2/faqs/galaxy/histories_archive.md
    why: The GTN FAQ behind the archive test and the user path it walks, including the switch to another history afterwards.
    load_when: Reviewing test_history_archive.py or considering more archive coverage.
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: Which other test groups are still to be extracted, so re-scope expansions don't take another group's tests.
    load_when: Scope evaluation and handoff.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How navigation.yml selectors and parameterized SmartTargets resolve.
    load_when: Adding or reviewing navigation.yml entries.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Decorators, SeleniumIntegrationTestCase and test placement; its upload helper names are stale, so read the code for uploads.
    load_when: Reviewing test structure.
research_requests:
  - vault/agents/gx_research/todo/e2e_tests_upload_activity_helpers.md
```
