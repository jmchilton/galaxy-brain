Run via Fable 5.2 (claude-fable-5-2) at low effort.

## Coordinator top-line

Nothing to refactor. I applied the one optional suggestion: "keeps an edited list identifier" moved into the baseline commit, now `463ea263bf2`. The baseline commit is sixth, after the pushed cherry-picks; it touches one test file none of them touch, so it can be cherry-picked onto `release_26.2` alone.

No refactoring of the base branch was performed.

This run was read-only: I read `git log`/`git show` for `origin/release_26.2..HEAD` (8 commits) and the surrounding component code. No tests, builds or linters were run and the worktree was not touched. One optional history change is recommended below; it is not applied.

## Commits 1-5

Unchanged since the earlier run (`earlier_drafts/1/baseline_refactor.md`), and its conclusion stands: every non-test hunk changes behavior, and commits 1-4 must stay byte-identical `cherry-pick -x` copies of upstream #24113.

## The three new commits

- `6ee1a24ff3b` Baseline tests: test-only. It adds the `gridRows` / `gridContext` / `swapOnlyPair` helpers and one test that the created payload has forward and reverse exchanged. The helpers already sit in this commit, so the fix commit has no test scaffolding to split out.
- `9f094a12b7c` Fix: the `onSwap` rewrite (17 lines in `PairedOrUnpairedListCollectionCreator.vue`) is the fix itself. It extracts no helper and moves no code, so there is nothing behavior-preserving to put ahead of it.
- `ad78f4c2be4` Selenium test: two additive `navigation.yml` selectors, one test and one assertion helper. The selectors are inert without the test, and the test clicks the swap icon, so it needs both the cherry-picks (on the base the icon's click listener does not fire) and the swap fix. It cannot move earlier.

## Does the baseline commit sitting 6th matter?

No. It does not depend on anything before it:

- It touches one file, and the diff's base blob (`f99d3493c02`) is the `release_26.2` blob of that file. None of commits 1-5 touch it, so the commit applies to `origin/release_26.2` as is.
- The test calls `onSwap` through the grid `context` with a stubbed `AgGridVue`. It never renders `PairedDatasetCellComponent` or a `FontAwesomeIcon`, so the compat-mode change and the button markup in commits 1-4 do not affect it.

It can be cherry-picked onto the base as its own PR without reordering the branch. Moving it to the front would mean force-pushing over the five pushed commits for no gain.

## Optional: one test belongs in the baseline commit

Of the five tests added by the fix commit, "keeps an edited list identifier when the pair is swapped" should pass before the fix. The old in-place swap never replaced the row, so its `identifier` survived. That makes it a pin on behavior the fix must preserve, not a regression test, and by the project convention it belongs in `6ee1a24ff3b`.

The other four fail on the base by my reading, so they are correctly in the fix commit:

- "shows a swapped pair as a new grid row": the row id stayed `pair:a` and `datasets` was the same object.
- "unpairs a swapped pair": `onRemove` looked up `pair:b`, found nothing, and the pair row stayed.
- "removes a swapped pair": same failed lookup.
- "splits a swapped pair when one of its datasets leaves the history": same failed lookup, leaving `pair:a` beside `single:b`.

Moving the one test rewrites only commits 6-8. As of the local remote refs these are not on `jmchilton/backport_24113_icon_listeners_26_2` (only the first five are), so no force-push is needed. It is a small tidy-up and safe to skip.

## Not verified

All pass/fail claims above come from reading the code, not from running the tests against the base. The coordinator should confirm the identifier test passes on `6ee1a24ff3b` before moving it.
