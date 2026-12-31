---
upstream_base_branch: dev
pr: 25629
pr_title: Add Storybook so client tests can be watched and checked for accessibility
---
# Client test readability and Storybook foundation

- [PR #25629](https://github.com/galaxyproject/galaxy/pull/25629)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/vitest_story_foundation)

## Status

Status: `ready` (2026-12-31) — head `5c48a6e15f9`; John reviewed it up to `cc3e7d0f266`, before the two review-fix commits.

[#25629](https://github.com/galaxyproject/galaxy/pull/25629) opened 2026-12-30 against `dev`; mvdbeek commented 2026-12-31, and [the fixes and replies](review_response_mvdbeek_1.md) are up.

CI on `5c48a6e15f9` is running; both client test jobs passed on the fork, and `cc3e7d0f266` was all green.

## For review

[PR description](pr_description.md) · [titles](pr_titles.md) · [tags](pr_tags.md) · [polish debrief](polish_debrief.md) · [implementation debrief](implementation_debrief.md)

## Scope

Extracted from the [standing branch](../../../../../agents/gx_standing/standing_branches/vitest_story_play/index.md) so the infrastructure can land ahead of domain batches. The full lanes remain the demo, to be restacked onto this branch. Worktree: `~/projects/worktrees/galaxy/branch/vitest_story_foundation` (`git worktree add`, not ghwt).

1. README readability guidance (`9f0e88c2bd6`).
2. Readability examples: parseBool, UserBeaconSettings, Register, RDMDestinationSelector (adds `fileSources` factory), HistoryExportWizard factory use, GDropdownItem.
3. Storybook infra, stories, plays and a11y in one commit (`a77751a33d0` + `9784684e281`). Monaco `editor.main.js` type dropped (its consumer is the later ToolSource story). Lockfile regenerated against current dev.
4. GDropdownItem story + play. Standalone item stories now render inside `role="menu"`, fixing axe `aria-required-parent` (red in the trial, green after).
5. HistoryExportWizard story + play (`57a5f234753` + `8ff7257aa59`); no `a11y: todo` exceptions left.
6. `client-unit.yaml` runs `pnpm test:browser` in its own `client-story-test` job.

## Decisions

- 2026-11-02 John: story and play infra merge into one commit; browser CI blocking, in its own commit; add HistoryExportWizard; name `vitest_story_foundation`; make this the base of the other lanes.

- 2026-12-26 John: rebase, harden and polish this branch without opening a PR; then rebase `vitest_readability` onto it and `vitest_story_play` onto that.

- 2026-12-27 John: the switch accessibility fix goes into its own bug-fix branch, and this branch is rebased onto that.

- 2026-12-30 John: reviewed this branch on GitHub, not in the differential review. At his request `human_review.md` was written by hand, for the pushed head `cc3e7d0f266`. Then he asked for the PR to be opened.

- 2026-12-30 John: the PR description argues for the whole Storybook effort from the start, with the slides, and concedes that this branch converts only a few tests and that the full value shows in #24300.

- 2026-12-31 John: push the fixes for mvdbeek's review and post the replies. Every 12 hours look for new reviews and do the same: take the mechanical, correct fixes and ask him about design decisions.

## Rebased onto dev — 2026-12-29

Both prerequisites merged (#25547, #25554), so this sits directly on `dev` `cf8586b5346`. Previous head `3c853a07141` is at `refs/archive/restack-20261229/vitest_story_foundation`. All 14 commits kept; no conflicts, but the merged `pnpm-lock.yaml` had a dangling `lru-cache` entry, now repaired without changing any version this branch adds. Browser tests 10 of 10, its 8 specs (47 tests) pass.

Against the reviewed `e27f0e5bdf1`: 26 of 38 files changed (lockfile aside), mostly in `.storybook/`, `tests/vitest/` and the HistoryExportWizard story, and three commits are new.

## Rebased onto the accessibility fixes — 2026-12-27

Previous head `8d3fbd1c46a` is at `refs/archive/restack-20261227/vitest_story_foundation`. The 14 commits are unchanged except for the `vue-multiselect` patch hash in the lockfile. Browser tests 10 of 10, the 8 specs it touches (46 tests) and type-check pass; the full suite ran on the two lanes above.

## Rebased onto dev — 2026-12-26

All 11 commits kept; commit SHAs under Scope and in the 2026-11-02 validation are from before this rebase. Hardening then rewrote the history into 14 commits, listed in [baseline_refactor.md](baseline_refactor.md); interface changes the lanes must follow are in [thermo_nuclear_review.md](thermo_nuclear_review.md). Previous head `e27f0e5bdf1` is at the local ref `refs/archive/restack-20261226/vitest_story_foundation`.

- Register: kept this branch's version; dev had only dropped the ignored `mocks` option.
- tsconfig: kept both sides (dev's `vega-embed` path, our Storybook paths).
- Lockfile: regenerated from dev's; `@vitest/browser-playwright` locked to vitest's 4.1.11.
- HistoryExportWizard: dev's new "file name is required" assertion moved into the `SuggestsRemoteFileName` play. Dev's `g-form-input` class assertion was dropped as an implementation detail.
- GDropdownItem: dev's `checked` tests merged without a conflict but called a removed `mount` helper; they now mount through the story helper, in the GDropdownItem commit.

## Validation — 2026-12-26

At `d68a978b5dd`: type-check passes (needs `NODE_OPTIONS=--max-old-space-size=4096`). Full unit suite: 820 files; five 5-second timeouts in `HistoryView.test.js` and `Workflow/Editor/Index.test.ts` on a loaded machine, and both files pass alone. Browser project: 2 files, 12 tests, run just before a unit-test-only fix.

## Validation — 2026-11-02

Full unit suite at the infra commit: 675 files, 5,485 tests, one skipped. Type-check after infra, GDropdownItem and HistoryExportWizard commits. Browser cold cache at tip: 2 files, 12 tests. `build-storybook` passes. Frozen-lockfile install passes.

## Gotchas

- Local pre-commit configs copied from `.pre-commit-config.yaml.sample` before the infra commit reformat `.storybook/public/mockServiceWorker.js`; commit that file with `SKIP=prettier` or update the local config.
- A warm Storybook vite cache from an earlier, narrower run can fail with `Failed to fetch dynamically imported module … deps/axe-core.js`; rerun or clear `node_modules/.cache/storybook`.
