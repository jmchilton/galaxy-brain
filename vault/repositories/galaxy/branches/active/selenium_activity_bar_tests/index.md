---
upstream_base_branch: dev
related_records: galaxy/issues_incubator/activity_bar_drop_creates_no_activity
---
# Activity Bar, masthead and flatten UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_activity_bar_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_activity_bar_tests)

## Status

Being implemented by `gx_workhorse`: an extraction from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) of the Activity Bar hide and show test, the logged-out masthead test, the `list:list:paired` flatten test and two renames.

No PR.

No CI yet.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): extra room for scope expansion, a second and third included, while the branch stays mostly new, valuable tests and test infrastructure. No product behavior changes beyond selectors and inert attributes; record product bugs as incubating issues or in the debrief.
