---
upstream_base_branch: release_26.0
related_records: galaxy/branches/selenium_stories_core
---
# Import galaxy.celery only where galaxy-test-base's celery fixture needs it

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:galaxy_test_base_celery_import_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_test_base_celery_import_26_0)

## Status

One commit, head `7c166e1b963`; hardened 2026-12-26 with no changes and READY, polish started.

No PR.

CI pending.

## Scope

`galaxy_test.base.api` imports `galaxy.celery` at module level, but `galaxy-test-base` doesn't depend on `galaxy-app`. On a clean install of the published 25.1.3 or 26.1.2 package, `import galaxy_test.base.api` raises `ModuleNotFoundError`. #23525 introduced it on `release_25.1`. The import now happens inside the `celery_parameters` fixture.

With this fix `galaxy_test.base.populators` still doesn't import from a clean install: `gxformat2` is unbounded, and `rocrate` and `galaxy-schema` aren't declared. That's a recommended follow-up branch, not part of this one.

## Decisions

- 2026-12-26, John: split from [`selenium_stories_core`](../selenium_stories_core/index.md) (#24137) into its own PR against `release_26.0`.
- 2026-12-26, John: add no tests. The commit is small and atomic; keep it as is.
- #24137 keeps its own copy as its first commit, because its new package suite needs it. Drop that copy once this merges forward to `dev`.

## Notes

[Implementation debrief](implementation_debrief.md) · [Import check evidence](import_check_evidence.md) · [Scope evaluation](scope_evaluation.md) · [Codex review](codex_review.md) · [Baseline refactor](baseline_refactor.md)
