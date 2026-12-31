---
upstream_base_branch: release_26.2
child_branches: issue_25633_paired_names_narrow_26_2
related_records:
  - galaxy/issues/25633
  - galaxy/branches/issue_25633_paired_names_narrow_26_2
---
# Fix test_build_paired_list_swapped under Selenium

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:selenium_paired_list_swapped_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_paired_list_swapped_26_2)

## Status

Polished at `ee5ddeca065`, waiting for John's final review: three commits on the `jmchilton` remote ([polish_debrief.md](polish_debrief.md)).

No PR. Ready to open from [pr_description.md](pr_description.md), with [pr_titles.md](pr_titles.md) and [pr_tags.md](pr_tags.md).

Fork CI on `ee5ddeca065` is greenish: Selenium tests ([52843439163](https://github.com/jmchilton/galaxy/actions/runs/52843439163)), Playwright and Unit tests pass, and the reds are diagnosed as unrelated in [polish_debrief.md](polish_debrief.md).

## Decisions

- Base `release_26.2`: the test fails there, not only on `dev`.
- Re-scoped once, to a test-side expansion. The one-commit fix is kept as alt `selenium_paired_list_swapped_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- The clipped names are a real UI bug that this branch does not fix: incubating issue [`paired_builder_pair_names_clipped`](../../../issues_incubator/incubating/paired_builder_pair_names_clipped/index.md).
