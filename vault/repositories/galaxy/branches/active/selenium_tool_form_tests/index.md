---
upstream_base_branch: dev
---
# Tool form UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_tool_form_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_tool_form_tests)

## Status

READY for review: implemented and hardened twice by `gx_workhorse`, an extraction from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) with two approved scope expansions. Head `d34e416bf23`, 29 commits on `dev`. See [`implementation_debrief.md`](implementation_debrief.md).

No PR.

Fork CI: the Selenium workflow on an earlier head failed only `test_build_paired_list_swapped`, which fails on `dev`; the run on the final head was queued at hand-off.

## Scope

Eleven E2E tests of the tool form, with the helpers they need: favoriting and unfavoriting a tool from its form and from the panel, the anonymous form, running over several datasets, filling and rerunning a multiple data parameter, the newer version badge, and Run disabled without a required dataset.

Two product bugs found on the way are incubating issues: [`tool_form_newer_version_badge_noop`](../../../issues_incubator/incubating/tool_form_newer_version_badge_noop/index.md) and [`tool_panel_no_results_lists_all_tools`](../../../issues_incubator/incubating/tool_panel_no_results_lists_all_tools/index.md).

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): extra room for scope expansion, a second and third included, while the branch stays mostly new, valuable tests and test infrastructure. No product behavior changes beyond selectors and inert attributes; record product bugs as incubating issues or in the debrief.
