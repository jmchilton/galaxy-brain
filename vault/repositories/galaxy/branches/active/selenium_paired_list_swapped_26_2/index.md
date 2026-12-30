---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/paired_builder_pair_names_clipped
---
# Fix test_build_paired_list_swapped under Selenium

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:selenium_paired_list_swapped_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_paired_list_swapped_26_2)

## Status

Implemented and hardened at `a8c72a684a1`, READY for review: three commits on the `jmchilton` remote ([implementation_debrief.md](implementation_debrief.md)).

No PR.

The fork's Selenium tests pass the swap test with the first commit; the run on the final head, [52838211294](https://github.com/jmchilton/galaxy/actions/runs/52838211294), is pending.

## Decisions

- Base `release_26.2`: the test fails there, not only on `dev`.
- Re-scoped once, to a test-side expansion. The one-commit fix is kept as alt `selenium_paired_list_swapped_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- The clipped names are a real UI bug that this branch does not fix: incubating issue [`paired_builder_pair_names_clipped`](../../../issues_incubator/incubating/paired_builder_pair_names_clipped/index.md).
