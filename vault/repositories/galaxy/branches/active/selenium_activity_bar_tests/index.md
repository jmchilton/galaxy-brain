---
upstream_base_branch: dev
related_records:
  - galaxy/issues_incubator/activity_bar_drop_creates_no_activity
  - galaxy/issues_incubator/workflow_editor_options_panel_closes_on_change
  - galaxy/issues_incubator/activity_bar_second_reset_no_effect
---
# Activity Bar, masthead and flatten UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_activity_bar_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_activity_bar_tests)

## Status

Polished ([debrief](polish_debrief.md)) and waiting for John's final review: head `1ba08185f4a`, 25 commits on `dev`, nineteen new browser tests of the Activity Bar, the panels around it, the masthead and Apply Rules.

No PR; the [description](pr_description.md), [titles](pr_titles.md), [tags](pr_tags.md) and [checklist](pr_checklist.md) are ready.

Fork CI is green on the head, on Playwright and on the dispatched [Selenium tests](https://github.com/jmchilton/galaxy/actions/runs/53131774023) run.

## Background

Hardened by `gx_workhorse` after two scope expansions ([debrief](implementation_debrief.md)). An extraction from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) (`df06deb0e09`, `2a601f1b71e`, `cb5582d8ca4`, `53757906691`). Three Vue components get inert attributes only.

## Alt branches

- [`selenium_activity_bar_tests_alt_original_scope`](alts/original_scope.md): the three extracted tests and two renames.
- [`selenium_activity_bar_tests_alt_first_expansion`](alts/first_expansion.md): the branch before its second expansion.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): extra room for scope expansion, a second and third included, while the branch stays mostly new, valuable tests and test infrastructure. No product behavior changes beyond selectors and inert attributes; record product bugs as incubating issues or in the debrief.
