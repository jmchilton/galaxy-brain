---
upstream_base_branch: dev
related_records:
  - galaxy/issues_incubator/sse_entry_points_stale_after_stop
  - galaxy/issues_incubator/starting_interactive_tool_no_target_ui
---
# Interactive Tools panel UI tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:selenium_interactive_tool_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_interactive_tool_tests)

## Status

Polished and ready for John's final review: see [polish_debrief.md](polish_debrief.md), [pr_description.md](pr_description.md), [pr_titles.md](pr_titles.md) and [pr_tags.md](pr_tags.md). Implemented and hardened by `gx_workhorse`: [implementation_debrief.md](implementation_debrief.md). Head `1f665297e92`, 25 commits on `dev`.

An extraction from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md) of the Interactive Tools panel tests (`fbb369bf97c`, `8e06fb292dc`), expanded twice to 20 browser tests of every page that shows interactive tools. Six Vue components get inert attributes only.

No PR.

Fork CI on the head is green, Integration Selenium and Playwright included. The dispatched 'Selenium tests' run fails only `test_build_paired_list_swapped`, whose fix (#25634) hasn't reached `dev`. macOS startup gets no runner on the fork.

## Alt branches

- [`selenium_interactive_tool_tests_alt_original_scope`](alts/original_scope.md): the two extracted tests.
- [`selenium_interactive_tool_tests_alt_first_expansion`](alts/first_expansion.md): 13 tests.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): extra room for scope expansion, a second and third included, while the branch stays mostly new, valuable tests and test infrastructure. No product behavior changes beyond selectors and inert attributes; record product bugs as incubating issues or in the debrief.
