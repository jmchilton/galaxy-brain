---
upstream_base_branch: release_26.0
pr: 24539
---

# issue_24485_collection_count_zero_26.0

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:issue_24485_collection_count_zero_26.0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_24485_collection_count_zero_26.0)

## Status

[#24539](https://github.com/galaxyproject/galaxy/pull/24539) merged into `release_26.0` 2026-11-25 as `0ef2e789203`; the rest of this section predates the merge.

Polished and approved at `8eb7779ec8a`.

[#24539](https://github.com/galaxyproject/galaxy/pull/24539) opened 2026-10-28.

Fork CI complete; only red (`Test (3.14)` unit; `test_trs_proxy`, external server) unrelated, 3.10 unit green.

## Issue

Fixes [#24485](https://github.com/galaxyproject/galaxy/issues/24485). Issue record: `vault/repositories/galaxy/issues/queued/24485/`.

## Decisions

- Base `release_26.0`: regression from `6178df3dcff` (min/max for test output collections, 26.0); `release_25.1` still checks `count is not None`.
- Scope as implemented (scope eval); Codex no findings.

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Polish debrief](polish_debrief.md) · [Implementation debrief](implementation_debrief.md) · [Scope evaluation](scope_evaluation.md) · [Test challenges](test_challenges_debrief.md) · [Codex review](codex_review.md) · [Baseline refactor](baseline_refactor.md)

## CI Diagnosis (`8eb7779ec8a`, 2026-11-06)

Unclear, likely unrelated: 6 Selenium library tests (`has_n_items() missing driver`), far from `verify/interactor.py`; not confirmed on base.
