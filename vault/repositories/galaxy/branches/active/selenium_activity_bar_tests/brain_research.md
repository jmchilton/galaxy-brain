```yaml
documents:
  - path: vault/repositories/galaxy/branches/merged/selenium_apply_rules_nest_menus/implementation_debrief.md
    why: The sibling menu-driven Apply Rules test (nesting), its `assert_rule_builder_source` and column-selector target, and the rule builder helper follow-ups it left.
    load_when: Implementing or reviewing the flatten test, or expanding into rule builder behavior.
  - path: vault/projects/playwright/training_findings/26.2/faqs/galaxy/activity_bar_how_to_enable.md
    why: What the hide and show test covers in the More panel, and that tooltip GButtons render `data-title`, not `title`.
    load_when: Extracting the Activity Bar test and the selector rename.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: GButton and tooltip rendering, `data-title`, disabled state, and what each E2E backend sees.
    load_when: Choosing selectors for More panel, bar or masthead buttons.
  - path: vault/repositories/galaxy/branches/merged/activity_settings_availability/implementation_debrief.md
    why: Which activities the More panel lists (optional and available), a bug fixed there and covered only by Vitest.
    load_when: Asserting More panel contents or expanding the Activity Bar tests.
  - path: vault/repositories/galaxy/branches/merged/shared_activity_availability/pr_description.md
    why: "`isActivityAvailable` gates shared by the bar, More panel and command palette; anonymous access and palette exclusions stay in the palette."
    load_when: Expanding into anonymous or configuration-dependent activity behavior.
  - path: vault/repositories/galaxy/reviews/active/25498/learning_galaxy.md
    why: Activity Bar, store persistence and shell layout, and an open PR that changes ActivityBar, Masthead and activityStore.
    load_when: Planning expansions (persistence, drag reorder, masthead) and hardening selectors.
  - path: vault/repositories/galaxy/branches/merged/user_activation_register_masthead/implementation_debrief.md
    why: Masthead Register coverage already on dev (`register(via_masthead=True)`), so the logged-out masthead test should not redo it.
    load_when: Implementing or expanding the masthead test.
  - path: vault/projects/playwright/training_findings/26.2/topics/galaxy-interface/faqs/flatten-list-list-paired-to-list-paired.md
    why: The user path and expected output behind the flatten test.
    load_when: Implementing the flatten test.
  - path: vault/projects/playwright/faqs_26_2.yaml
    why: FAQ findings and coverage gaps next to these tests (grep `activity_bar`, `flatten`, `masthead`, `analyze_data`).
    load_when: Choosing expansions.
  - path: vault/projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md
    why: Per-commit notes on the source work (under older SHAs; grep `activity_bar`); it records the Activity Bar test as green under Playwright only.
    load_when: Comparing with the source branch and before the Selenium pass.
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: Which test groups are still to be extracted, so expansions don't take another group's tests.
    load_when: Scope evaluation and handoff.
  - path: vault/repositories/galaxy/branches/active/selenium_tool_form_tests/implementation_debrief.md
    why: Open sibling branch editing `test_tool_form.py`, `navigates_galaxy.py` and `navigation.yml`, plus its Selenium backend fixes; this branch must merge cleanly and not redo them.
    load_when: Adding helpers or selectors, and before the git merge-tree check.
  - path: vault/repositories/galaxy/branches/active/selenium_interactive_tool_tests/implementation_debrief.md
    why: The other open sibling on `navigates_galaxy.py` and `navigation.yml`; also the latest fork CI and Selenium dispatch results to compare against.
    load_when: The merge-tree check and reading fork CI.
  - path: vault/repositories/galaxy/branches/merged/selenium_paired_list_swapped_26_2/implementation_debrief.md
    why: A test green under Playwright and red under Selenium, and how the fork's Selenium workflow confirmed the fix.
    load_when: The Selenium pass and diagnosing failures.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How `navigation.yml` selectors and parameterized SmartTargets resolve.
    load_when: Adding or reviewing navigation entries.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Decorators, test classes, populators and waits; says nothing on the Activity Bar.
    load_when: Writing or reviewing test structure.
research_requests:
  - vault/agents/gx_research/todo/client_application_shell_and_activity_bar.md
  - vault/agents/gx_research/todo/rule_builder_apply_rules.md
```
