---
upstream_base_branch: release_26.2
pr: 25552
pr_title: "[26.2] Fix click and drop handlers on FontAwesome icons, and swapping a pair in the paired list builder"
---
# backport_24113_icon_listeners_26_2

- [Pull request #25552](https://github.com/galaxyproject/galaxy/pull/25552)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/backport_24113_icon_listeners_26_2)

## Status

[#25552](https://github.com/galaxyproject/galaxy/pull/25552) merged into `release_26.2` 2026-12-28 as `4bbc5b4b246`; the rest of this section predates the merge.

Head `597ff8d53f7`, nine commits on `release_26.2`: four cherry-picks of [#24113](https://github.com/galaxyproject/galaxy/pull/24113), one upload icon test, and four commits fixing and testing swap in the paired list builder.

[#25552](https://github.com/galaxyproject/galaxy/pull/25552) opened 2026-12-27, out of draft, after John's differential review at that head.

Fork CI at that head is greenish: the only red is macOS startup, whose jobs never got a runner.

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Checklist](pr_checklist.md) · [Polish debrief](polish_debrief.md) · [Implementation](implementation_debrief.md) · [Re-scope](implementation_rescope_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Review](subagents/normal_review.md) · [Review of the swap fix](subagents/normal_review_rescope.md) · [Test challenges](test_challenges_debrief.md) · [E2E polish](polish_e2e_tests_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Screenshots](screenshot_debrief.md) · [Alt: original scope](alts/original_scope.md) · [First round](earlier_drafts/1/implementation_debrief.md)

## Decisions

- Scope is the whole PR, as mvdbeek and ahmedhamidawan agreed on #24113, plus one test that clicks the workbook upload icon.
- On 2026-12-27 John widened the scope to fix swap in the paired list builder, which the repaired swap button reaches. The original five commits are kept as `backport_24113_icon_listeners_26_2_alt_original_scope`.
- Commits 1-4 stay identical to upstream. Merging forward to `dev` conflicts in `compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`; keep `dev`'s side. The swap commits merge cleanly.
- Open for John: whether the swap fix should also go to `release_26.1`, where the same code is reachable.
