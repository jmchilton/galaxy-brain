# Re-scope debrief

On 2026-12-27 John asked to fix the swap bug the first hand-off reported and to widen the branch to include it.

## What changed

- The original five commits are kept as `backport_24113_icon_listeners_26_2_alt_original_scope` at `f7d2a113764` on the fork. See [alts/original_scope.md](alts/original_scope.md).
- Four commits were added on top; the first five were not rewritten and nothing was force-pushed.
  - `463ea263bf2` Baseline tests: two unit tests that pass before the fix.
  - `3152c491cc3` The fix: `onSwap` replaces the row and refreshes the grid, with two unit tests that fail before it.
  - `7865c5175d8` A Selenium test, `test_build_paired_list_swapped`, with selectors and `data-description` attributes on the forward and reverse names.
  - `597ff8d53f7` Puts the swap button's selector back on its icon class, so the pair cell merges into `dev` without a conflict.

## The fix

`onSwap` exchanged `forward` and `reverse` on the pair object in place. The row id is `pair:<forward id>`, so it went stale, and AG Grid saw the same object under the same id and did not redraw. `onRemove` looks a row up by the id rebuilt from the current forward dataset, so Unpair, Remove and the history reconcile all missed the row.

The fix builds a new row with the exchanged datasets and the new id, keeps the identifier, outer identifier and status, splices it into the same position and calls `_refresh()`.

Alternatives the review weighed and rejected: rebuilding with `pairedRow()` (loses an edited identifier and the status), a direction-independent id (changes a contract existing tests pin), and mutating in place while reassigning the id (leaves the old object shared with the cell renderer).

## Process

- The [normal review](subagents/normal_review_rescope.md) of the fix found nothing blocking. Its point that unit tests cannot see a redraw led to the Selenium test.
- The second [scope evaluation](scope_evaluation.md) says keep, so no further re-scope.
- The baseline commit is sixth, not first, because the first five commits were already pushed. It depends on none of them.
- The first round's debriefs are in `earlier_drafts/1/`. The re-harden reran every step against the new commits; it did not re-review commits 1-5, which are unchanged.
