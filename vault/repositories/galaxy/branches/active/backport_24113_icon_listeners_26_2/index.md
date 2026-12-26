---
upstream_base_branch: release_26.2
---
# backport_24113_icon_listeners_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:backport_24113_icon_listeners_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/backport_24113_icon_listeners_26_2)

## Status

Status: `branches_implemented_needs_ci`, READY. Head `f7d2a113764`, five commits on `release_26.2` at `6724495c325`: four cherry-picks of [#24113](https://github.com/galaxyproject/galaxy/pull/24113) and one new test.

No PR; John reviews first.

CI on the fork at `f7d2a113764`: Client Unit Testing passed, six other workflows were queued on 2026-12-26.

[Implementation](implementation_debrief.md) · [Initial implementation](initial_implementation_debrief.md) · [Research](brain_research.md) · [Review](subagents/normal_review.md) · [Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Screenshots](screenshot_debrief.md)

## Decisions

- Scope is the whole PR, as mvdbeek and ahmedhamidawan agreed on #24113, plus one test that clicks the workbook upload icon.
- Commits 1-4 stay identical to upstream. Merging forward to `dev` conflicts in `compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`; keep `dev`'s side.
- Open for John: the repaired swap button in the paired list builder reaches an old bug (swap shows no change, and Unpair or Remove after it misbehave). `dev` and 26.1 have it too. Ship as is, fix swap first, or hold.
