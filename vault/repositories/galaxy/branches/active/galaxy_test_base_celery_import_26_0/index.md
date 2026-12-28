---
upstream_base_branch: release_26.0
pr: 25541
related_records:
  - galaxy/branches/selenium_stories_core
  - galaxy/branches/galaxy_test_base_clean_install_26_0
pr_title: "[26.0] Fix `import galaxy_test.base.api` without galaxy-app installed"
---
# Import galaxy.celery only where galaxy-test-base's celery fixture needs it

- [PR #25541](https://github.com/galaxyproject/galaxy/pull/25541)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_test_base_celery_import_26_0)

## Status

One commit, head `7c166e1b963`; hardened and polished with no code changes; John signed off the diff at that SHA 2026-12-26.

[#25541](https://github.com/galaxyproject/galaxy/pull/25541) is open against `release_26.0`, not draft; mergeable, no reviews yet.

PR CI is green on `7c166e1b963` (2026-12-27).

## Scope

`galaxy_test.base.api` imports `galaxy.celery` at module level, but `galaxy-test-base` doesn't depend on `galaxy-app`. On a clean install of the published 26.0.2 package, `import galaxy_test.base.api` raises `ModuleNotFoundError`; 25.1.3 and 26.1.2 carry the same import but weren't install-tested. #23525 introduced it on `release_25.1`. The import now happens inside the `celery_parameters` fixture.

With this fix `galaxy_test.base.populators` still doesn't import from a clean install: `gxformat2` is unbounded, and `rocrate` and `galaxy-schema` aren't declared. [`galaxy_test_base_clean_install_26_0`](../galaxy_test_base_clean_install_26_0/index.md) fixes that.

## Decisions

- 2026-12-26, John: split from [`selenium_stories_core`](../selenium_stories_core/index.md) (#24137) into its own PR against `release_26.0`.
- 2026-12-26, John: add no tests. The commit is small and atomic; keep it as is.
- #24137 keeps its own copy as its first commit, because its new package suite needs it. Drop that copy once this merges forward to `dev`.

## Notes

[PR description](pr_description.md) · [PR titles](pr_titles.md) · [PR tags](pr_tags.md) · [PR checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md)

[Implementation debrief](implementation_debrief.md) · [Import check evidence](import_check_evidence.md) · [Scope evaluation](scope_evaluation.md) · [Codex review](codex_review.md) · [Baseline refactor](baseline_refactor.md)
