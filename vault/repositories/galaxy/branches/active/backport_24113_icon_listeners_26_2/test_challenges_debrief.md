Run via claude-fable-5-2 at low effort.

## Coordinator top-line

I kept all of the subagent's changes: two unit tests dropped, the baseline test widened to two pairs, a helper renamed. I then moved "keeps an edited list identifier" into the baseline commit, since it passes before the fix, and swapped the local `Pair` type for the existing `DatasetPair`. The file has 13 tests: 11 pass on pre-fix code at the baseline commit, 13 pass with the fix.

Hashes below are from before the commits were rebuilt; they are now `463ea263bf2` (baseline) and `3152c491cc3` (fix).

# Test challenges debrief

Covers only the client unit tests that commits `6ee1a24ff3b` (baseline) and `9f094a12b7c` (swap fix) added to `client/src/components/Collections/PairedOrUnpairedListCollectionCreator.test.ts`. The Selenium test and `navigation.yml` were challenged by a different agent. The tests of the first five commits are in `earlier_drafts/1/test_challenges_debrief.md`.

Of the six tests, I dropped two, widened one and left three. The file now has 13 tests (was 15). All 13 pass with the fix. With the fix reverted in the working tree, 2 fail at their own assertion and 11 pass. The edits are uncommitted.

## Changed

- **Dropped "shows a swapped pair as a new grid row, so the grid redraws it".** It asserted the row id string and that `datasets` is a new object. With AG Grid stubbed, that only proves the component replaced the object, not that anything redraws. The Selenium test `test_build_paired_list_swapped` asserts the redraw in a browser, and the remove and split tests cover what a stale row id breaks.
- **Dropped "unpairs a swapped pair into its two datasets".** The Selenium test unlinks a swapped pair and pairs it again, so the unit test repeated it. The stale row id is still pinned at the unit layer by the remove and split tests, which Selenium does not cover.
- **Widened the baseline test to two pairs.** It is now "creates a swapped pair with its forward and reverse datasets exchanged, in its place in the list": it swaps the first of two pairs and asserts both elements of the payload in order. The fix replaces the row with `splice`, and nothing pinned that the swapped row keeps its position. It passes with and without the fix, so it still belongs in the baseline commit.
- **Renamed the helper `swapOnlyPair` to `swapFirstPair`** to match, and removed `onUnpair` from the `GridContext` type, which no longer has a user.

## Not acted on

- **"keeps an edited list identifier when the pair is swapped" passes without the fix.** Left in place; the coordinator is moving it into the baseline commit. It is worth keeping because the fix builds a new row, and this is the only test that would catch the new row losing the identifier.
- **"removes a swapped pair" and "splits a swapped pair when one of its datasets leaves the history" test one invariant through two callers.** Kept both. They fail differently without the fix (the pair row stays; the pair row stays next to a new unpaired row), each is a bug a user would hit, and neither is in the Selenium test.
- **The tests call `onSwap` and `onRemove` through AG Grid's `context` instead of clicking a button.** The buttons live in a cell renderer that the stubbed grid never mounts. Rendering the real grid in jsdom is not practical, and the click path is covered by Selenium.
- **The baseline test calls the exposed `attemptCreate`.** It is the component's public entry point (`defineExpose`), which the parent wizard calls, so this is not reaching into internals.
- **`mount` instead of the README's preferred `shallowMount`.** The whole file uses `mount` and reads the grid stub's props; not changed for two tests.
- **The older test "does not re-pair mates the user unpaired" repeats the `context` cast that `gridContext` now wraps.** It predates these commits, so it was left alone.
- **No test for swapping twice, or for a swap called with a pair that is no longer in the grid.** The first works by construction once a single swap does. The second is a silent return that a user can't reach while the grid redraws.

## Details

### Runs

Command: `cd client && TMPDIR=$HOME/.cache/gb-tmp npm_config_use_node_version=22.20.0 pnpm exec vitest run --maxWorkers=2 src/components/Collections/PairedOrUnpairedListCollectionCreator.test.ts`

Fix reverted with `git show 9f094a12b7c -- <vue> | git apply -R`, restored with `git checkout -- <vue>` after each run.

| State | Before my edits | After my edits |
| --- | --- | --- |
| With the fix | 15 pass (not rerun by me before editing) | 13 pass |
| Fix reverted | 11 pass, 4 fail | 11 pass, 2 fail |

Failures with the fix reverted, before my edits:

| Test | Assertion failure |
| --- | --- |
| shows a swapped pair as a new grid row | `['pair:a']` is not `['pair:b']` |
| unpairs a swapped pair into its two datasets | `['single:b', 'single:a', 'pair:a']` is not `['single:b', 'single:a']` |
| removes a swapped pair | `['pair:a']` is not `[]` |
| splits a swapped pair when one of its datasets leaves the history | `['pair:a', 'single:b']` is not `['single:b']` |

After my edits the last two fail the same way, and the baseline test and the identifier test pass.

`pnpm exec eslint <file> --quiet` and `pnpm exec prettier --check <file>` are clean.

### Overlap with the Selenium test

Read, not run: `test_build_paired_list_swapped` (commit `ad78f4c2be4`) swaps a pair and asserts the names shown in the row, unlinks and re-pairs the swapped pair, then creates the collection and asserts forward and reverse from the API. It does not remove a swapped pair, change the history under the builder, edit the identifier, or have a second pair.
