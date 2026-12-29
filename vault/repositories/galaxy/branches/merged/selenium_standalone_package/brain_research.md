```yaml
documents:
  - path: vault/projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md
    why: Which gxui commits (5a-5d, 7k, 7l, 7n) make up this branch, the open "too big for one PR" question, and later commits (f4918b8d62d's preferences.activity rename) assigned to this PR but not on the branch.
    load_when: Scope evaluation and deciding what belongs in the PR.
  - path: vault/agents/gx_standing/standing_branches/galaxy_ui_driver/index.md
    why: galaxy_ui_driver is stacked on this branch and this PR is next in John's order, so renamed or re-signatured methods must be reported for the restack.
    load_when: Before changing any public method, and at handoff.
  - path: vault/repositories/galaxy/branches/active/selenium_stories_core/decomposition_debrief.md
    why: "#24137 adds a galaxy_test package suite at test/unit/test_selenium/, where it expects 7l's loose test/unit/test_selenium_test_context.py to move, and records the isolated package test and mypy flow."
    load_when: Reviewing test placement, packaging checks and conflicts with #24137.
  - path: vault/repositories/galaxy/branches/active/selenium_stories_core/implementation_debrief.md
    why: How context.py and test_context.py were reconciled between that PR and dev, both of which this branch also edits.
    load_when: Noting likely conflicts with #24137.
  - path: vault/projects/playwright/GALAXY_UI_SKILL_DESIGN.md
    why: The consumer behind each change (no path-to-SmartTarget resolver, private upload hids and locators, URL prefix), in the Prerequisite PRs and MVP findings sections.
    load_when: Writing the PR motivation or judging whether an API addition has a caller.
  - path: vault/research/Component - E2E Tests Smart Components.md
    why: How Component, SelectorTemplate, SmartComponent and navigation.yml resolve paths, which resolve_component and sub_components change.
    load_when: Reviewing components.py and smart_components.py.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Layering of NavigatesGalaxy, contexts and test mixins; its upload helper names are stale, so read writing_tests.md and the code for uploads.
    load_when: Reviewing where moved helpers and mixins belong.
  - path: vault/repositories/galaxy/branches/merged/selenium_context_timeout_handler/implementation_debrief.md
    why: The standalone and Jupyter context construction path (#23947) that the consumer commit's standalone upload relies on.
    load_when: Reviewing context.py changes or the standalone-context E2E test.
  - path: vault/projects/playwright/TEST_STORIES_RESCUE.md
    why: Prior decisions that each PR ships its first consumer and that galaxy-selenium never depends on galaxy-app.
    load_when: Scope evaluation.
  - path: vault/research/PR 21935 - Workflow Extraction Vue Conversion.md
    why: Structure of the extraction form and cards that the moved helpers drive and the new data-input-hid hook sits on.
    load_when: Reviewing the extraction helpers or the WorkflowExtractionForm.vue change.
research_requests:
  - vault/agents/gx_research/todo/galaxy_selenium_standalone_package.md
  - vault/agents/gx_research/todo/e2e_tests_upload_activity_helpers.md
```
