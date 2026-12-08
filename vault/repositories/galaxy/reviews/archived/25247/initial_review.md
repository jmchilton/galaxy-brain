# Post-merge review of #25247

Profile: `_shared/reviewers/default.md`. Model: Claude Opus 5.5, effort medium. Reviewed commit: `d50659b40194e451a4784fe6659ba7b3787bb3f4`.

Merged, so P1 here means "needs a follow-up fix now".

## What changed

This fixes two paths in the paired pasted-table route that have been broken since the original sample sheet commit (`d26605517e0`). Both left the Fill sheet grid empty.

| Path | Before | After |
| --- | --- | --- |
| One URI per line, custom filters typed in Auto Pairing | Step lists pairs; grid gets the pairs the built-in filters found (often none) | Grid gets the pairs the step lists |
| Two-column `forward<TAB>reverse` paste | Choosing Pasted Table auto-paired the empty paste, leaving `pairs = []`; `initialElements` treats `[]` as "have pairs", so no rows | Pairs cleared; rows come from the paste as you intended |

**Where it hooks in.** `useAutoPairing` (`usePairing.ts`) remembers the items given to `autoPair`. `onFilters` now re-pairs them with the typed filters, and a new `clearPairs` is called from the wizard's existing `watch(toAutoPair)`. Clearing also fixes a case the PR doesn't mention: clicking the Pasted Table card and then choosing Collection gave an empty grid, because the leftover `pairs = []` was checked before the collection.

`allPaired`, which hides the Auto Pairing step, was a computed over the current pairs. It is now a ref set only when the built-in filters run, so the step doesn't vanish once custom filters match everything.

**Fit with the original design.** Good. The wizard's steps, `toAutoPair`, `initialElements` and the grid contract are unchanged, and pairing still goes through `splitIntoPairedAndUnpaired`. What it doesn't change is the cause: `AutoPairing.vue` computes its own summary through `usePairingSummary` and emits only filter strings, so the same pairing now runs in two places that agree because they get the same inputs.

**The other user, `ListWizard.vue`.** Behavior is unchanged. It reads `countPaired` only right after `autoPair`, and never reads `pairs`; it passes the filters to its builder, which pairs for itself.

## Verdict

The fix is correct; nothing to revert and no P1. One small follow-up is worth doing: P2 1, naming the rows of a two-column paste. No PR does it yet: open #25257 (header-row pastes) edits the same wizard code but leaves two-column pastes alone, so a fix should be coordinated with it.

`SampleSheetWizard.test.ts` goes through the real wizard steps and passes in the #25258 worktree (with `pairing.test.ts`, 21 tests). `usePairing.ts` is identical on `origin/release_26.2`.

## Findings

### P2 1: A two-column paste fills the grid with blank identifiers, and importing them fails

The PR makes this route reachable, but unlike the one-column and auto-paired routes, its rows have no identifier: `[forward, reverse]` becomes `list_identifiers: ""`. Nothing checks for blanks before Import, in the grid or in the fetch schema (`name` is optional).

If the user doesn't type every name, each row is sent as a nested element named `""`. `persist_elements_to_hdca` calls `get_level("")` for each, which returns the same builder, so all rows collapse into one pair. `set_collection_elements` then hits `assert element.element_identifier`. This runs after the files have been downloaded.

Checked: calling `get_level("")` for two pairs leaves one element. I read the rest of the path: `nestedElement` sends `name: ""`, and `data_fetch.py` passes nested names through unchanged. I didn't run an import.

davelopez's approval mentions the blank column as optional polish, but not that importing it fails.

Suggested fix: name two-column rows in the wizard with the existing `guessNameForPair(forward, reverse, "", "", true)`, as they suggested, and make names unique as `withAutoListIdentifiers` does. Separately, the grid should refuse to import blank identifiers, since a user can also clear one by hand.

### P3 1: `ListWizard` now pays for pairing it never uses

Each filter edit there already ran the pairing once in `AutoPairing.vue`; `onFilters` now runs it again and discards the result. Pairing is quadratic while a filter is half-typed. Timing one run with names like `sample_1_forward.fastq.gz` and filters `_f`/`_r`: 9 ms for 200 datasets, 175 ms for 1000, 707 ms for 2000.

Optional. A fix that also removes the duplication: have `AutoPairing.vue` emit its summary with `on-update`, and let the wizard store that instead of recomputing it.
