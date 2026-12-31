```yaml
documents:
  - path: vault/repositories/galaxy/issues/closed/24445/debrief.md
    why: The store bug the second-tool test covers, fixed on dev by 4c8e88243a7 (#24467), so revert that for the red check; also notes the history item indicator, never checked at runtime.
    load_when: Extracting or reviewing the second-tool test, or expanding into the history item's interactive tool buttons.
  - path: vault/projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md
    why: Per-commit notes on the source work (batch 13, under older SHAs) and how sibling extractions were done; it predates the store fix merging.
    load_when: Comparing with the source branch and writing the debrief.
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: Which test groups are still to be extracted, so expansions don't take another group's tests (Activity Bar hide and show is one).
    load_when: Scope evaluation and handoff.
  - path: vault/projects/just_jesting_around/BUGS_FOUND.md
    why: "Already records that a failed stop from the interactive tools list leaves an unhandled rejection (grep `interactive-tool stop`); known, so don't re-file or fix it here."
    load_when: Writing a failed-stop test or recording product bugs.
  - path: vault/projects/playwright/faqs_26_2.yaml
    why: The GTN FAQ user paths behind these tests (grep `interactive_tools_`), with per-FAQ notes under training_findings/26.2/faqs/galaxy/ and the headless blank-frame observation for RStudio.
    load_when: Choosing expansions.
  - path: vault/research/Component - Dataset Display.md
    why: "The history dataset's display button opens a running tool's target (F8, `ContentItem.vue`), one of the untested neighbouring surfaces."
    load_when: Scope expansion.
  - path: vault/repositories/galaxy/branches/merged/activity_settings_availability/implementation_debrief.md
    why: Interactive Tools is hidden from the activity bar and settings when disabled; covered only by Vitest.
    load_when: Scope expansion.
  - path: vault/repositories/galaxy/branches/active/selenium_tool_form_tests/implementation_debrief.md
    why: Open sibling branch that edits navigates_galaxy.py and navigation.yml; this branch must stay independent and merge cleanly with it.
    load_when: Adding helpers or selectors, and before the git merge-tree check.
  - path: vault/repositories/galaxy/branches/merged/selenium_upload_history_tests/implementation_debrief.md
    why: Choices from the same extraction process (selector hooks, updating a stock tour in the same commit, what to tell the standing branch to drop).
    load_when: Hardening and the final debrief.
  - path: vault/repositories/galaxy/branches/merged/selenium_paired_list_swapped_26_2/implementation_debrief.md
    why: A test green under Playwright and red under Selenium, and how the fork's Selenium workflow confirmed the fix.
    load_when: The Selenium pass and reading fork CI.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: GButton and GLink rendering on the interactive tools list page, and where disabled state and tooltips differ between backends.
    load_when: Adding selectors for the list page or the tool run page.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How navigation.yml selectors and parameterized SmartTargets resolve.
    load_when: Adding or reviewing navigation.yml entries.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Decorators, SeleniumIntegrationTestCase and test placement; its upload guidance is stale.
    load_when: Reviewing test structure.
research_requests:
  - vault/agents/gx_research/todo/interactive_tools.md
  - vault/agents/gx_research/todo/sse_live_updates.md
```
