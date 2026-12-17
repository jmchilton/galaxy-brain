---
upstream_base_branch: release_26.2
pr: 24225
---

# extract_next_followups

- [#24225](https://github.com/galaxyproject/galaxy/pull/24225)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/extract_next_followups)

Fixes notebook-to-workflow extraction, report references and editor behavior after #22860. Base: `release_26.2` (retargeted from `dev` 2026-10-17; #22860 first ships in 26.2).

## Status

`ci_wait`: draft [WIP] at John's request, rebased 2026-12-17 onto `release_26.2` `83352de1b38`; head `f65c07955a2`, mergeable.

Rebase conflicts were all against #25344 (mvdbeek: readable report labels, editor after create, Extract in preview) and pyupgrade/tool-version helpers. `reconcile_report_labels` now takes a `step_name` callable so #25344's tool display-name labels fit the branch's callable design. #25344 doesn't cover any of this PR's fixes. Unit (128), vitest (264) and `TestNotebookWorkflowExtractionReport` API (20) pass. Pre-rebase head kept locally as `backup/extract_next_followups_pre_rebase_20261217`.

PR CI running on `f65c07955a2`.

## Decisions and references

- Baseline prefix (first 8 commits) cut as [`extract_next_followups_baseline`](../../merged/extract_next_followups_baseline/index.md); merged as [#24368](https://github.com/galaxyproject/galaxy/pull/24368) 2026-10-28. Pre-rebase head kept locally as `backup/extract_next_followups_pre_rebase_20261028`.
- Original scope kept as `extract_next_followups_alt_original_scope` ([alt](alts/original_scope.md)).
- John: H3 accept quotes, M7 lock star (C+B), plain-history copies collapse server-side, `rebase -i` approved for this branch's history rewrites; 2026-10-17: retarget to `release_26.2`, E5 rename/drop `report_title`, do E6+E7, drop `test_extract_button_visible_in_notebook_editor`, E8 explain only, then do E8 (local copy in synthesized boundary rows).
- PR: [description](pr_description.md) · [titles](pr_titles.md) · [tags](pr_tags.md) · [polish debrief](polish_debrief.md)
- 2026-10-28: the route rename `c076821e882` was split out as [`pages_extraction_summary_rename_26.2`](../pages_extraction_summary_rename_26.2/index.md). The fixes that also apply to 26.1 (E6, E7, names-parallel 400, user-tool summary) were ported to [`extraction_hid_copies_pdf_sections_26.1`](../extraction_hid_copies_pdf_sections_26.1/index.md). They stay on this branch until those merge, and merge-forward should drop or reconcile them.
- [Plan](plan.md) · [Tracking history](tracking_history.md) · [Scope evaluation](scope_evaluation.md) · [Re-scope debrief](implementation_rescope_debrief.md) · [Screenshots](screenshot_debrief.md) · earlier debriefs in `earlier_drafts/`.

- [#24525](https://github.com/galaxyproject/galaxy/pull/24525) (guerler, sharing page → pages API) is independent: different `router.js` hunk, no shared files.
- [#24705](https://github.com/galaxyproject/galaxy/pull/24705) (mvdbeek, open on `dev`) fixes a flaky test and `_row_with_output_id` HDA/HDCA id collision in `test_pages_history_attached.py`; expect a small merge-forward conflict there.
- Live PR body still has the pre-#24595 API-rename text and a toast screenshot captioned as the published-workflow preview; `pr_description.md` is updated (screenshot not retaken).
