---
upstream_base_branch: dev
---
# Tool form UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_tool_form_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_tool_form_tests)

## Status

Being implemented by `gx_workhorse`: an extraction from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md).

No PR.

No CI yet.

## Scope

E2E tests for the tool form, with the helpers they need: favoriting a tool from its form, and running a tool over several datasets, which extends the form filler.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): extra room for scope expansion, a second and third included, while the branch stays mostly new, valuable tests and test infrastructure. No product behavior changes beyond selectors and inert attributes; record product bugs as incubating issues or in the debrief.
