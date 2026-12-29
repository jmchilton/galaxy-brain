---
upstream_base_branch: dev
pr: 24137
related_records: galaxy/branches/galaxy_test_base_celery_import_26_0
---
# selenium_stories_core

- [PR #24137](https://github.com/galaxyproject/galaxy/pull/24137)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_stories_core)

Writes Selenium and Playwright test screenshots, and tours, as Markdown, HTML and PDF stories.

## Status

Rebased onto `dev` `bdcf3575aba` 2026-12-29 after #25559 merged: 10 commits, head `4dd9b2a12fb`, with the celery commit dropped.

The PR is open, mergeable, not a draft and has no reviews; the human-read box is John's to tick.

CI on `4dd9b2a12fb` passed except `test_unsharing` under Playwright, a race already on `dev` that also failed on `perf/export-jobs-eager-load`; that job was rerun 2026-12-29.

## Decisions waiting on John

- Keep the Selenium stale-highlight fix here? Recommended: yes.
- Re-read the tests and comments changed by the two December rebases, then tick the human-read box in the PR.

Earlier heads on `jmchilton`: `selenium_stories_core_backup_20261226` (`c9cbdb03895`) and `selenium_stories_core_backup_20261229` (`fbe5f753726`).

## Decisions

- 2026-12-26, John: the `galaxy.celery` import fix gets its own PR against `release_26.0`, [`galaxy_test_base_celery_import_26_0`](../../merged/galaxy_test_base_celery_import_26_0/index.md). It merged forward, and the commit was dropped here 2026-12-29.

## Notes

[Re-review debrief](rereview_debrief_2026-12-26.md) · [PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Tracking history](tracking_history.md)

[Polish debrief](polish_debrief.md) · [Decomposition debrief](decomposition_debrief.md) · [Implementation debrief](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Test challenges](test_challenges_debrief.md) · [Codex review](codex_review.md) · [Thermo-nuclear review](thermo_nuclear_review.md) · [Scope evaluation](scope_evaluation.md) · [Review follow-ups](review_followups_2026-10-14.md) · [Dependency-lock CI fix](dependency_lock_ci_2026-10-15.md)

Earlier: [Polish](old/polish_debrief.md) · [PR description](old/pr_description.md) · [Titles](old/pr_titles.md)
