---
pr: 24300
upstream_base_branch: dev
record: galaxy/branches/vitest_story_play
---
# Storybook for client test review

- [PR #24300](https://github.com/galaxyproject/galaxy/pull/24300) · [branch record](../../../../repositories/galaxy/branches/active/vitest_story_play/index.md)

Move client test setup into Storybook stories and user-visible assertions into browser play functions, with accessibility checks.

## Children

- [`stacked_checkbox_target_size`](../../../../repositories/galaxy/branches/merged/stacked_checkbox_target_size/index.md) — [#25547](https://github.com/galaxyproject/galaxy/pull/25547) · `merged` · `prerequisite` — Keeps stacked checkboxes, switches and radios 24px apart, so the wizard stories need no a11y exception.
- [`fix_client_a11y_warnings`](../../../../repositories/galaxy/branches/merged/fix_client_a11y_warnings/index.md) — [#25554](https://github.com/galaxyproject/galaxy/pull/25554) · `merged` · `prerequisite` — Fixes the client causes of the 124 accessibility failures and 7 console warnings the stories found.
- [`vitest_story_foundation`](../../../../repositories/galaxy/branches/active/vitest_story_foundation/index.md) — [#25629](https://github.com/galaxyproject/galaxy/pull/25629) · `open` · `extracted` — README guidance, six readability examples, Storybook/play/a11y infra, GDropdownItem and HistoryExportWizard stories, blocking browser CI. Reviewed by John on GitHub (2026-12-30).
- [`vitest_readability`](../../../../repositories/galaxy/branches/active/vitest_readability/index.md) — [#24038](https://github.com/galaxyproject/galaxy/pull/24038) · `draft` · `stacked` — Client test readability rewrite. Rebased 2026-12-29.
- [`vitest_stories`](../../../../repositories/galaxy/branches/active/vitest_stories/index.md) — `wip` · `related` — Superseded 2026-11-02: folded into this branch's combined stories + play lane; not restacked.
- [`fix_story_a11y`](../../../../repositories/galaxy/branches/merged/fix_story_a11y/index.md) — [#24046](https://github.com/galaxyproject/galaxy/pull/24046) · `merged` · `extracted` — Accessibility repairs found by the story audit.
- [`fix_story_a11y_followups`](../../../../repositories/galaxy/branches/merged/fix_story_a11y_followups/index.md) — [#24285](https://github.com/galaxyproject/galaxy/pull/24285) · `merged` · `extracted` — Follow-up accessibility repairs.
- [`vitest_real_api_calls`](../../../../repositories/galaxy/branches/active/vitest_real_api_calls/index.md) — `wip` · `related` — Recorded real API responses for client tests; still on the old `vitest_readability` head (`a54dfb1b450`).

## Decisions

- Title `[RFC][WIP] Adopt Storybook for richer, easier review of client unit tests` chosen by John 2026-10-20; keep draft.
- Extract small domain batches (roughly 5–10 tests) when John requests.
- 2026-11-02 John: one round straight onto the foundation; collapse stories and play into one lane (one commit per component). Stack: dev → `vitest_story_foundation` → `vitest_readability` → `vitest_story_play` (also `vitest_real_api_calls`, `vitest_readability_with_churn` on readability).
- 2026-12-26 John: refresh, harden and polish `vitest_story_foundation`, no PR yet. Then rebase `vitest_readability` onto it and `vitest_story_play` onto that; the lanes keep descending on each other.
- 2026-12-27 John: the switch accessibility fix gets its own bug-fix branch, `stacked_checkbox_target_size`; the foundation is rebased onto it.
- 2026-12-27 John: story failures that are the client's fault are fixed upstream, in a branch ahead of this work: `fix_client_a11y_warnings`. The rest is fixed in the lane that owns it.
- 2026-12-30 John: open the foundation PR, #25629.
- 2026-12-29: #25547 and #25554 merged; John asked for a fresh rebase. Stack: dev → `vitest_story_foundation` → `vitest_readability` → `vitest_story_play`.
- 2026-12-27: all lanes rebased onto it. Stack: dev → `stacked_checkbox_target_size` → `fix_client_a11y_warnings` → `vitest_story_foundation` → `vitest_readability` → `vitest_story_play`.
- 2026-12-27, earlier: both rebases done. Stack: dev → `stacked_checkbox_target_size` → `vitest_story_foundation` → `vitest_readability` → `vitest_story_play`.
