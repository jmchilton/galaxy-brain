---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues/25633
  - galaxy/branches/issue_25633_paired_names_narrow_26_2
pr_title: "[26.2] Fix the paired list swap test under Selenium and fail it under Playwright when names are clipped"
pr: 25634
---
# Fix test_build_paired_list_swapped under Selenium

- [PR #25634](https://github.com/galaxyproject/galaxy/pull/25634)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_paired_list_swapped_26_2)

## Status

Merged to `release_26.2` 2026-12-31, head `ee5ddeca065`; not yet merged forward to `dev`.

[#25634](https://github.com/galaxyproject/galaxy/pull/25634) is merged.

## Decisions

- Base `release_26.2`: the test fails there, not only on `dev`.
- Re-scoped once, to a test-side expansion. The one-commit fix is kept as alt `selenium_paired_list_swapped_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).
- The clipped names are a real UI bug that this branch does not fix: [#25633](https://github.com/galaxyproject/galaxy/issues/25633).
