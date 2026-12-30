# Implementation debrief

STATUS: READY

`test_build_paired_list_swapped` failed under Selenium because the pair's dataset names are clipped out of a narrow grid column. Selenium counts that as not displayed; Playwright does not. The branch makes the test build its pairs in a grid wide enough for the names, and makes the test fail on both backends if they are clipped again. Three commits on `release_26.2`, head `a8c72a684a1`, on the `jmchilton` remote.

**The cause is also a real bug that users see, and this branch does not fix it.** With any side panel open in a 1280 px window (the Tools panel is open by default), a paired row in the builder shows "FC" and "RE" and no dataset names. See "The UI bug" below.

## Cause

Evidence: the debug artifacts of fork run [52727231952](https://github.com/jmchilton/galaxy/actions/runs/52727231952), then a local Selenium run (Chrome for Testing 159) that measured the cell.

- The pairing works: the grid has one `pair:` row with both names in the DOM. The click, the row order and AG Grid's redraw are not involved.
- The test uploads through the Upload activity, which leaves its panel open. At the 1280 px test window the builder's grid is then 399 px wide.
- The grid scales its columns to fit: Dataset(s) gets 149 px.
- In the pair cell the drag handle, two buttons and the "FORWARD 1:" label come first, so the name starts 197 px into a 149 px cell. Its container is 7 px wide with `overflow: hidden`.
- Selenium treats an element fully clipped by an `overflow: hidden` ancestor as not displayed. Playwright's visible check ignores clipping. Both use the same window size.
- The grid fits its columns once, when it is created. Closing the panel afterwards leaves the column at 149 px.

It fails on `release_26.2` itself, so the base stays `release_26.2`. Nothing upstream fixes it.

## What the branch does

1. `924d773d688` adds the `upload_activity.panel` selector and `upload_activity_close()` on the upload mixin, and the swap test closes the panel before the builder opens. The grid is then about 700 px wide and the names show.
2. `21ece00f200` adds `is_fully_clipped` (`lib/galaxy/selenium/clipping.py`) and `NavigatesGalaxy.assert_not_fully_clipped`. The swap test calls it for both names, so Playwright, the backend on pull requests, fails too when they are clipped. A driver unit test covers it on both backends.
3. `a8c72a684a1` replaces the repeated paste-and-select code in the file with `_upload_and_select_pasted(*names)`. The auto match and manual match tests close the panel too, so their screenshots show names. `test_build_paired_list_show_original` and `test_build_paired_unpaired_list` still build in the narrow grid.

No timeout was raised, no sleep added, and the assertion is stricter than before.

## The UI bug

A pair's names need a grid of about 580 px. With a side panel open at 1280 px the grid is 399 px.

I did not fix it here. No small change shows the names at 399 px: 197 px of handle, buttons and label come before the name. The choices are a wide minimum for the pair column with sideways scrolling, which pushes the other columns off screen, or a rework of the cell. Both are design decisions. [`issue_25617_sample_sheet_narrow_26_0`](../issue_25617_sample_sheet_narrow_26_0/index.md) already changes this grid's column minimums on `release_26.0`.

It is recorded, with measurements and options, as the incubating issue [`paired_builder_pair_names_clipped`](../../../issues_incubator/incubating/paired_builder_pair_names_clipped/index.md); a `gx_issues` agent has prepared it. When the cell is fixed, drop the three `upload_activity_close()` calls from the test file, and the swap test then guards the narrow layout on both backends.

## Scope

The first scope evaluation recommended a test-side expansion, which I took ([implementation_rescope_debrief.md](implementation_rescope_debrief.md)). The original one-commit fix is the alt `selenium_paired_list_swapped_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)). The second evaluation says keep as implemented ([scope_evaluation.md](scope_evaluation.md)); it also lays out how the three commits could be split into separate PRs.

## Choices for John

- **Driver-level clip check, not done.** The thermo-nuclear review's finding 3: make the Playwright driver's visible waits treat a fully clipped element as not displayed, as Selenium does, and delete `assert_not_fully_clipped`. Then every test gets the guard. It changes "visible" for the whole suite and `dev` has rewritten those functions, so it is a follow-up for `dev`, with a full Playwright run. `scope_evaluation.md` has the verification steps.
- **Closing the panel in three tests.** It moves those tests off the default layout until the UI bug is fixed. Two sibling tests stay on it.
- **Hard-coded hids in the upload helper.** Codex suggested deriving them from the history. Every caller starts from a new history, so I left it.

## Hardening

| Step | Result |
| --- | --- |
| Normal review, twice | [subagents/normal_review.md](subagents/normal_review.md), [subagents/rescope_review.md](subagents/rescope_review.md) |
| Test challenge | Added the driver unit test for the clip check. [test_challenges_debrief.md](test_challenges_debrief.md) |
| Codex review | Found the clip check used the border box; fixed. [codex_review.md](codex_review.md) |
| Thermo-nuclear review | One parameterized upload helper; script as a module constant. [thermo_nuclear_review.md](thermo_nuclear_review.md) |
| Baseline refactor | No reorder. [baseline_refactor.md](baseline_refactor.md) |
| Scope evaluation | Keep as implemented. [scope_evaluation.md](scope_evaluation.md) |
| Branch check | black, isort and ruff pass. mypy reports nothing on the changed lines; its other errors in these test files are on `release_26.2` too. |

Skipped: the E2E polish step (the branch adds no E2E test), the performance challenge (no queries or fetching), and screenshots (no client change).

## Verification

- **Fork, base:** Selenium tests run [52807733946](https://github.com/jmchilton/galaxy/actions/runs/52807733946) on `release_26.2` at `445a341bf1d`. The swap test is the only failure in its chunk (1 failed, 266 passed).
- **Fork, commit 1 alone:** run [52814383871](https://github.com/jmchilton/galaxy/actions/runs/52814383871). The swap test and every other collection builder test passed. One other test failed, `test_dataset.py::test_history_dataset_assign_interval_columns`; it passed in the base run and the branch does not touch it.
- **Fork, final head:** run [52838211294](https://github.com/jmchilton/galaxy/actions/runs/52838211294) on `a8c72a684a1` was still queued when this was written.
- **Local, Selenium and Playwright:** the whole of `test_collection_builders.py` passed on both (13 passed each) with the helper refactor; the three tests that close the panel passed again on both with the final clip script.
- **Negative check:** with the swap test's close call disabled, Playwright fails with `AssertionError: the pair's forward dataset name is clipped out of view` and Selenium with the original timeout.
- **Unit:** `test/unit/selenium/test_has_driver.py::TestClipping` passes on `selenium`, `playwright` and `proxy-selenium`.
- **Merge forward:** `git merge-tree origin/dev HEAD` is clean. `test_build_list_of_lists` keeps its inline upload for that reason.

Not rerun locally after the last amend: `test_build_list_of_lists`, which went back to its `release_26.2` text.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/differential-review/snapshots/20261230T205749Z-hardening-a8c72a684a15.json
  hardening @ a8c72a684a15 vs origin/release_26.2 (merge-base 445a341bf1dc)
  since 20261230T202248Z-implementation-f287711456ba:
    commits: 1 same, 0 rebased, 0 changed, 2 new, 2 dropped
    hunks:   2 carried, 4 changed, 12 new, 2 dropped
    new     21ece00f2000 Fail the swap test on both backends when a pair's names are clipped
    new     a8c72a684a15 Share one paste-and-select helper between the collection builder tests
```
