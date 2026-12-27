---
upstream_base_branch: release_26.2
---
# backport_24113_icon_listeners_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:backport_24113_icon_listeners_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/backport_24113_icon_listeners_26_2)

## Status

Status: `branches_implemented_needs_ci`, READY. Head `597ff8d53f7`, nine commits on `release_26.2` at `6724495c325`: four cherry-picks of [#24113](https://github.com/galaxyproject/galaxy/pull/24113), one test for the workbook upload icon, and four commits that fix and test swapping a pair in the paired list builder.

No PR; John reviews first.

CI on the fork at `597ff8d53f7` was queued on 2026-12-27. At `f7d2a113764` Client Unit Testing and Client linting passed.

[Implementation](implementation_debrief.md) · [Re-scope](implementation_rescope_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Review](subagents/normal_review.md) · [Review of the swap fix](subagents/normal_review_rescope.md) · [Test challenges](test_challenges_debrief.md) · [E2E polish](polish_e2e_tests_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Screenshots](screenshot_debrief.md) · [Alt: original scope](alts/original_scope.md) · [First round](earlier_drafts/1/implementation_debrief.md)

## Decisions

- Scope is the whole PR, as mvdbeek and ahmedhamidawan agreed on #24113, plus one test that clicks the workbook upload icon.
- On 2026-12-27 John widened the scope to fix swap in the paired list builder, which the repaired swap button reaches. The original five commits are kept as `backport_24113_icon_listeners_26_2_alt_original_scope`.
- Commits 1-4 stay identical to upstream. Merging forward to `dev` conflicts in `compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`; keep `dev`'s side. The swap commits merge cleanly.
- Open for John: whether the swap fix should also go to `release_26.1`, where the same code is reachable.
