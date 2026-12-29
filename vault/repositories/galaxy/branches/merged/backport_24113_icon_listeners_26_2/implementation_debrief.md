# Implementation debrief

**STATUS: READY.** Backport of [#24113](https://github.com/galaxyproject/galaxy/pull/24113) to `release_26.2`, plus a fix for swapping a pair in the paired list builder. Head `597ff8d53f7`, nine commits on base `6724495c325`, pushed to `jmchilton`. No PR.

```
created .../differential-review/snapshots/20261227T035432Z-hardening-597ff8d53f73.json
  hardening @ 597ff8d53f73 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261227T035313Z-hardening-7865c5175d8f:
    commits: 8 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   26 carried, 2 changed, 0 new, 0 dropped
    new     597ff8d53f73 Select the swap button in the pair cell by its icon
```

## What the branch is

- Commits 1-4: `git cherry-pick -x` of the four commits of #24113, unchanged since the first hand-off.
- Commit 5 (`f7d2a113764`): a unit test that clicks the workbook upload icon.
- Commit 6 (`463ea263bf2`): baseline unit tests for swap; they pass before the fix.
- Commit 7 (`3152c491cc3`): the swap fix in `PairedOrUnpairedListCollectionCreator.vue`, with two unit tests that fail before it.
- Commit 8 (`7865c5175d8`): Selenium test `test_build_paired_list_swapped`.
- Commit 9 (`597ff8d53f7`): a one-line selector change so the pair cell merges forward cleanly. It can be squashed into commit 8.

The re-scope is described in [implementation_rescope_debrief.md](implementation_rescope_debrief.md). The original five commits are the alt branch in [alts/original_scope.md](alts/original_scope.md).

## Checks on the swap work

| Check | Result |
|---|---|
| Unit tests in `client/src/components/Collections/` | 120 of 120 pass at `7865c5175d8` |
| Baseline commit on pre-fix code | 11 of 11 pass |
| Fix's two unit tests with the fix reverted | Both fail (`['pair:a']` instead of `[]`; `['pair:a', 'single:b']` instead of `['single:b']`) |
| `test_build_paired_list_swapped`, Playwright backend | Passes with its two manual-pairing siblings at `7865c5175d8`. With the fix reverted it fails at the first check after Swap |
| `pnpm type-check` | Passes at `7865c5175d8` |
| ESLint and Prettier on the changed client files; ruff, black, isort on the Selenium file | Pass |
| Real browser, by hand | Swap redraws the row; Swap then Unpair gives two unpaired rows; Swap then Remove empties the grid; three swaps in a row toggle each time |

Not rerun for the re-scope: the full client unit suite (the first round's result stands for commits 1-5; fork CI covers the rest) and the `galaxy-ui` type check (the branch does not touch that package). The last commit was not rerun in a browser; it restores the selector the first passing runs used. Fork CI at `597ff8d53f7` was queued when this was written.

The first round's checks and browser results for commits 1-5 are in [earlier_drafts/1/implementation_debrief.md](earlier_drafts/1/implementation_debrief.md).

## For John to decide

- **Send the swap fix to `release_26.1` too?** `onSwap` and `onRemove` are the same on 26.1, 26.0 and 25.1, and on Vue 2 the swap icon has always been clickable, so Unpair and Remove after Swap misbehave there. This was read, not run. The `.vue` hunk applies to 26.1; the unit tests conflict and the Selenium test needs the backport under it. See [scope_evaluation.md](scope_evaluation.md).
- **Three bugs behind the workbook icon are still open**, all the same on `dev`: a workbook with no data rows leaves the rule builder blank; a second workbook keeps the first one's mapping (read, not run); a rejected drop leaves the icon highlighted (read, not run).
- **Any grid refresh resets a manually dragged row order.** Swap now does this too, like Unpair, Remove and Pair.
- **The PR is no longer a pure backport.** If it should be, the alt branch is the pure one and commits 6-9 cherry-pick onto it cleanly as a second PR.

## Merge forward

Merging into `dev` at `7a37cb6d63d` conflicts, in files this branch touches, in `compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`, as before; keep `dev`'s side. The swap commits merge without conflict. `dev` has the same `onSwap`, so the fix arrives there by the merge.

## Hardening

[Review of the fix](subagents/normal_review_rescope.md) · [Test challenges](test_challenges_debrief.md) · [E2E polish](polish_e2e_tests_debrief.md) · [Codex](codex_review.md) · [Code quality](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Screenshots](screenshot_debrief.md)

No review found a defect in the fix. Changes made from them: the Selenium test itself, two unit tests dropped as covered by it, the baseline test widened to two pairs, one test moved into the baseline commit, the existing `DatasetPair` type reused, a shorter comment, and named selectors for the forward and reverse dataset names.

Not applicable: the performance challenge (no queries or fetching changed) and mypy beyond the one test file, where a direct run reports the same untyped-function notes as every existing test in it.
