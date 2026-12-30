```yaml
documents:
  - path: vault/repositories/galaxy/branches/merged/selenium_tool_form_helpers/implementation_debrief.md
    why: Design and known limits of `ToolFormFiller` and `tool_form_fill`, which this branch extends, including what could not be verified locally (harness tool tests need tool requests and Celery).
    load_when: Implementing or reviewing the list-of-hids fill.
  - path: vault/repositories/galaxy/branches/merged/selenium_tool_form_helpers/polish_e2e_tests_debrief.md
    why: Pitfalls in this code, such as `v-g-tooltip` blanking a data mode button's `title` under Playwright, the waits that replaced sleeps, and how Selenium was run locally.
    load_when: Touching data mode selectors, waits or running Selenium.
  - path: vault/repositories/galaxy/branches/merged/selenium_tool_form_use_cached_job/implementation_debrief.md
    why: Selenium flake where the form's default dataset pick landed after the test's own pick; also `tool_form_set_switch` and follow-ups on hand-rolled switch toggles.
    load_when: Writing tests that select data right after `tool_open`.
  - path: vault/repositories/galaxy/branches/active/tool_form_job_count/implementation_debrief.md
    why: Unmerged work on the same form, tests and `navigation.yml`, with batch job counts, a `tool_form_select_collection` helper and a multiselect tag-close selector fix.
    load_when: Scope evaluation (don't redo batch mode coverage it adds) and the merge-tree check.
  - path: vault/repositories/galaxy/branches/active/issue_20657_input_processing_mode/implementation_debrief.md
    why: Unmerged rewrite of FormData batch and map-over hints, with its own `test_tool_form.py` additions and `navigation.yml` changes.
    load_when: Asserting hint text or expanding into data input modes.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: GButton rendering, `aria-disabled` and tooltip behaviour, which affect the favorite star and other title-based selectors.
    load_when: Adding or reviewing button selectors.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Decorators, test classes, populators and waits; says nothing on the tool form helpers, and its upload guidance is stale.
    load_when: Writing or reviewing test structure.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How `navigation.yml` selectors and parameterized SmartTargets resolve, with `tool_form` as the worked example.
    load_when: Adding or reviewing navigation entries.
  - path: vault/research/Component - Collection Tool Execution Semantics.md
    why: Linked versus cross-product batch expansion and how multiple and collection inputs map or reduce, which decides the expected job and output counts.
    load_when: Asserting multiple-dataset or map-over runs, or expanding into batch modes.
  - path: vault/research/PR 21842 - Tool Execution Migrated to api jobs.md
    why: The `/api/jobs` submission path behind `tool_form_execute`; stale on files, since `Tool/submit/` now falls back to `/api/tools` without Celery or typed parameters.
    load_when: A tool run behaves differently locally and on CI.
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: Which test groups are still to be extracted, so expansions don't take another group's tests.
    load_when: Scope evaluation and handoff.
  - path: vault/projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md
    why: Per-commit notes on the source work (the favorite commit is `00e0b665ce1` there, batch 15) and how sibling extractions were done.
    load_when: Comparing with the source branch.
  - path: vault/projects/playwright/faqs_26_2.yaml
    why: The FAQ findings behind both tests (grep `tools_favorite`, `tools_change_version`, `multiple datasets`) and other tool UI gaps found the same way.
    load_when: Looking for expansions.
  - path: vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/implementation_debrief.md
    why: A test green on PR CI under Playwright and red under Selenium, and how it was confirmed with the fork's Selenium workflow.
    load_when: Diagnosing Selenium-only failures.
  - path: vault/repositories/galaxy/branches/active/selenium_workflow_tests/polish_debrief.md
    why: Dispatching `selenium.yaml` on the fork and separating failures shared with `dev`.
    load_when: Running or reading fork Selenium CI.
research_requests:
  - vault/agents/gx_research/todo/client_tool_form.md
  - vault/agents/gx_research/todo/e2e_backend_differences.md
```
